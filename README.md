# ClaudeTraining

## Overview
A sales data Q&A agent powered by Claude. Ask natural-language questions about a sales dataset and get answers backed by real data.

## Project Structure
```
ClaudeTraining/
├── .github/workflows/      # CI/CD pipeline definitions
├── config/                 # Configuration files
├── data/
│   └── input/
│       └── sample_sales_data.csv
├── docs/                   # Documentation
├── outputs/                # Generated reports and dashboards
├── scripts/
│   └── run.sh              # Setup and launch script
├── src/
│   ├── agent.py            # Tools, schemas, and agentic loop
│   └── dashboard.py        # CLI interface
├── tests/                  # Test files
├── .env                    # API key (not committed)
├── .env.example            # API key template
└── requirements.txt
```

## Getting Started

### Prerequisites
- Python 3.9+
- An [Anthropic API key](https://console.anthropic.com/)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd ClaudeTraining

# Copy the environment template and add your API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=your_key_here
```

### Usage

#### Quick start (recommended)
```bash
bash scripts/run.sh
```

This automatically creates the virtual environment, installs dependencies, loads `.env`, and launches the agent.

#### Manual setup
```bash
# Create and activate venv
python -m venv venv
source venv/Scripts/activate   # Windows (Git Bash)
# source venv/bin/activate     # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Run the agent
python src/dashboard.py
```

Then type any question about the sales data, for example:
- `What are the total sales by region?`
- `Who is the top-performing salesperson?`
- `Show me all Laptop sales greater than $1000`

Type `exit` to quit.

## Contributing
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a pull request

## License
This project is licensed under the MIT License.
