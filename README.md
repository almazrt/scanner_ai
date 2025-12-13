# Scanner AI Agent

This Python agent processes files from the Scanner API using LangChain and Ollama.

## Features

- Automatically processes files from Scanner API
- Analyzes file content and creates logical category hierarchies
- Breaks data into atomic units and saves them with appropriate categories
- Marks processed files and parts as completed
- Detailed HTTP request/response logging

## Requirements

- Python 3.8+
- LangChain
- Ollama with qwen3:8b model
- Scanner API service running

## Installation

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Make sure Ollama is running with the qwen3:8b model:
   ```bash
   ollama pull qwen3:8b
   ```

3. Ensure the Scanner API service is running on `http://localhost:8000`

## Configuration

Edit the `.env` file to configure:
- `SCANNER_API_BASE_URL`: Base URL for the Scanner API
- `OLLAMA_BASE_URL`: Base URL for the Ollama service

## Usage

Run the agent:
```bash
python agent.py
```

The agent will:
1. Fetch the next unprocessed file from the Scanner API
2. Analyze its content using the LLM
3. Create appropriate categories if needed
4. Break the content into atomic units
5. Save each unit to the data endpoint
6. Mark the file and its parts as processed
7. Continue to the next file

## Components

- `agent.py`: Main agent implementation
- `tools.py`: API interaction tools for the agent
- `callbacks.py`: Custom callback handlers for logging
- `http_logger.py`: HTTP request/response logging with monkey patching
- `.env`: Environment configuration
- `requirements.txt`: Python dependencies

## How it Works

The agent uses a LangChain implementation with Ollama to:
1. Retrieve files and their parts from the Scanner API
2. Analyze content and determine appropriate categorization
3. Create hierarchical categories as needed
4. Split content into atomic semantic units
5. Store categorized data in the database
6. Track processing status through the API