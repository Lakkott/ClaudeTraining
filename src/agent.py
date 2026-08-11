"""
Core sales data Q&A agent: tools, schemas, and agentic loop.
"""

import json
import os
import pandas as pd
import anthropic

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "input", "sample_sales_data.csv")

df = pd.read_csv(DATA_PATH, parse_dates=["date"])


def filter_rows(column: str, value: str, operator: str = "eq") -> str:
    """Filter the dataframe and return matching rows as JSON."""
    col = df[column] if column in df.columns else None
    if col is None:
        return json.dumps({"error": f"Column '{column}' not found. Available: {list(df.columns)}"})

    if operator == "eq":
        result = df[col == value]
    elif operator == "contains":
        result = df[col.astype(str).str.contains(value, case=False, na=False)]
    elif operator == "gt":
        result = df[pd.to_numeric(col, errors="coerce") > float(value)]
    elif operator == "lt":
        result = df[pd.to_numeric(col, errors="coerce") < float(value)]
    else:
        return json.dumps({"error": f"Unknown operator '{operator}'. Use: eq, contains, gt, lt"})

    return result.to_json(orient="records", date_format="iso")


def compute_stats(column: str, group_by: str = "") -> str:
    """Compute statistics for a numeric column, optionally grouped."""
    if column not in df.columns:
        return json.dumps({"error": f"Column '{column}' not found. Available: {list(df.columns)}"})

    if group_by and group_by in df.columns:
        stats = df.groupby(group_by)[column].agg(["sum", "mean", "min", "max", "count"])
        return stats.reset_index().to_json(orient="records")

    series = pd.to_numeric(df[column], errors="coerce")
    return json.dumps({
        "sum": float(series.sum()),
        "mean": round(float(series.mean()), 2),
        "min": float(series.min()),
        "max": float(series.max()),
        "count": int(series.count()),
    })


def summarise_column(column: str) -> str:
    """Return value counts / unique values for a column."""
    if column not in df.columns:
        return json.dumps({"error": f"Column '{column}' not found. Available: {list(df.columns)}"})

    series = df[column]
    if pd.api.types.is_numeric_dtype(series):
        return json.dumps({
            "type": "numeric",
            "min": float(series.min()),
            "max": float(series.max()),
            "mean": round(float(series.mean()), 2),
            "unique_count": int(series.nunique()),
        })

    counts = series.value_counts().head(20).to_dict()
    return json.dumps({"type": "categorical", "value_counts": counts, "unique_count": int(series.nunique())})


def list_columns() -> str:
    """Return the column names and row count."""
    return json.dumps({
        "columns": list(df.columns),
        "row_count": len(df),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    })


TOOL_HANDLERS = {
    "filter_rows": lambda args: filter_rows(**args),
    "compute_stats": lambda args: compute_stats(**args),
    "summarise_column": lambda args: summarise_column(**args),
    "list_columns": lambda _: list_columns(),
}

TOOLS = [
    {
        "name": "list_columns",
        "description": "List all column names, data types, and total row count in the dataset.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "filter_rows",
        "description": (
            "Filter rows where a column matches a value. "
            "Returns matching rows as JSON records."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "column": {"type": "string", "description": "Column name to filter on"},
                "value": {"type": "string", "description": "Value to compare against"},
                "operator": {
                    "type": "string",
                    "enum": ["eq", "contains", "gt", "lt"],
                    "description": "Comparison operator: eq=equals, contains=substring, gt=greater than, lt=less than",
                },
            },
            "required": ["column", "value"],
        },
    },
    {
        "name": "compute_stats",
        "description": (
            "Compute sum, mean, min, max, and count for a numeric column. "
            "Optionally group by another column."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "column": {"type": "string", "description": "Numeric column to aggregate"},
                "group_by": {
                    "type": "string",
                    "description": "Optional column to group by (e.g. 'region' or 'product')",
                },
            },
            "required": ["column"],
        },
    },
    {
        "name": "summarise_column",
        "description": (
            "Summarise a column: value counts for categorical columns, "
            "range/mean for numeric ones."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "column": {"type": "string", "description": "Column name to summarise"},
            },
            "required": ["column"],
        },
    },
]

SYSTEM_PROMPT = f"""You are a data analyst assistant. You have access to a sales dataset with {len(df)} rows.

Dataset schema:
- id: row identifier
- name: salesperson name
- region: sales region (North, South, East, West)
- product: product sold (Laptop, Phone, Tablet, Monitor)
- sales: revenue in dollars
- units: number of units sold
- date: sale date (YYYY-MM-DD)

Use the provided tools to query the data before answering. Always base your answers on actual data from the tools rather than assumptions. Be concise and specific with numbers."""


def run_agent(user_question: str, client: anthropic.Anthropic) -> str:
    """Answer a question about the sales dataset using Claude with tool use.

    Runs the agentic loop: sends the question to Claude along with the
    available data tools, executes any tool calls Claude requests against
    the in-memory dataframe, and feeds the results back until Claude
    produces a final text answer.

    Args:
        user_question: The natural-language question to answer.
        client: An initialized Anthropic client used to call the API.

    Returns:
        The final text answer from Claude, or a placeholder string if no
        text response was produced or the loop stopped for another reason.
    """
    messages = [{"role": "user", "content": user_question}]

    while True:
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=4096,
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},  # cache system prompt + tools
                }
            ],
            tools=TOOLS,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return "(No text response)"

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    handler = TOOL_HANDLERS.get(block.name)
                    if handler:
                        result = handler(block.input)
                    else:
                        result = json.dumps({"error": f"Unknown tool: {block.name}"})

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            messages.append({"role": "user", "content": tool_results})
        else:
            return f"(Stopped: {response.stop_reason})"
