# Scanner AI Agent

This agent processes files from the Scanner API by:

1. Retrieving pending files and their parts
2. Analyzing content to identify categories
3. Creating appropriate category hierarchies
4. Saving processed data with proper categorization

## Features

- Connects to Scanner API to retrieve files and file parts
- Analyzes content using LangChain and Ollama
- Creates logical category hierarchies
- Saves organized data back to the API
- Marks processed files and parts
- Detailed HTTP request/response logging

## Requirements

- Python 3.8+
- Ollama with qwen3:8b model (or similar)
- Scanner API running locally

## Installation

```bash
# Clone the repository (if not already cloned)
# Navigate to the scanner_ai directory
cd scanner_ai

# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Create a `.env` file with the following variables:

```env
OLLAMA_BASE_URL=http://192.168.0.104:11434
OLLAMA_MODEL=qwen3:8b
SCANNER_API_BASE_URL=http://localhost:8000
```

## Usage

### Quick Start

```bash
# Using the startup script
./start.sh

# Or manually
python main.py
```

### Verification

To verify that all dependencies are installed correctly:

```bash
python verify_installation.py
```

### Testing

To run basic import and instantiation tests:

```bash
python test_agent.py
```

## How It Works

1. The agent connects to the Scanner API
2. It continuously polls for pending files
3. For each file part:
   - Uses LangChain agent to analyze content
   - Identifies or creates appropriate categories
   - Saves processed data with category associations
4. Marks files and parts as processed

## Documentation

- [AGENT_FUNCTIONALITY.md](AGENT_FUNCTIONALITY.md) - Detailed explanation of how the agent works
- [SOLUTION_SUMMARY.md](SOLUTION_SUMMARY.md) - Implementation summary and future improvements

## Troubleshooting

If you encounter issues:

1. Ensure Scanner API is running on the configured URL
2. Ensure Ollama is installed and the qwen3:8b model is available
3. Check that all dependencies are installed with `pip install -r requirements.txt`
4. Verify installation with `python verify_installation.py`

## License

This project is licensed under the MIT License.