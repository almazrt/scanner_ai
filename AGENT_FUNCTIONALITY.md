# Scanner AI Agent Functionality

## Overview

The Scanner AI Agent is designed to process files from the Scanner API by:

1. Retrieving pending files and their parts
2. Analyzing content to identify relevant categories
3. Creating appropriate category hierarchies
4. Saving processed data with proper categorization

## Architecture

The agent consists of several key components:

### 1. ScannerAPIClient
Handles all communication with the Scanner API:
- Retrieves pending files and their parts
- Manages category creation and retrieval
- Saves processed data entries
- Updates file and part statuses

### 2. Content Analysis Tools
Tools that help analyze and process content:
- `analyze_content`: Extracts potential categories and topics from text
- `get_existing_categories`: Retrieves all existing categories
- `create_new_category`: Creates new categories in the system
- `save_processed_data`: Saves processed data with category associations

### 3. Processing Logic
Core functions that orchestrate the processing workflow:
- `create_category_hierarchy`: Builds logical category structures
- `process_file_content`: Main processing function that handles files and parts

### 4. LangChain Agent
Uses LangChain to provide intelligent decision-making capabilities:
- Analyzes content using LLM
- Makes decisions about categorization
- Provides detailed logging of all actions

## Workflow

1. **Initialization**
   - Connect to Scanner API
   - Initialize LLM (Ollama/qwen3:8b)
   - Set up LangChain agent with tools

2. **File Processing Loop**
   - Retrieve next pending file from API
   - For each file part:
     - Use LangChain agent to analyze content
     - Identify appropriate categories
     - Create new categories if needed
     - Save processed data with category associations
   - Mark file and parts as processed

3. **Categorization Strategy**
   - Analyze content to extract key terms
   - Match against existing categories
   - Create new categories when needed
   - Maintain logical hierarchy of categories

## Configuration

The agent uses environment variables for configuration:
- `OLLAMA_BASE_URL`: Base URL for Ollama service
- `OLLAMA_MODEL`: Model to use for analysis
- `SCANNER_API_BASE_URL`: Base URL for Scanner API

## Dependencies

- Python 3.8+
- LangChain libraries
- Ollama with qwen3:8b model
- Scanner API service

## Running the Agent

```bash
# Using the startup script
./start.sh

# Or manually
python main.py
```