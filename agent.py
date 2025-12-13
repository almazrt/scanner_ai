import os
import logging
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from callbacks import RequestLoggingHandler
from tools import (
    get_next_file_with_part,
    get_file_part,
    create_category,
    get_categories,
    create_data,
    mark_part_processed,
    mark_file_processed
)
import http_logger  # Apply monkey patching for HTTP logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Setup model
model = ChatOllama(
    model="qwen3:8b",
    temperature=0.7,
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
)

# Define the system prompt for the agent
system_prompt = """You are an agent for processing and categorizing data from the Scanner API.

Your task:
1. Get the next unread file and its parts
2. Analyze the content - determine the theme, structure, data types
3. Create a logical hierarchy of categories (if they don't already exist):
   - Root category (parent_id=0) for the general theme
   - Subcategories for detailing
4. Break down the content into atomic semantic units
5. Save each unit in /data/ with the appropriate category
6. Mark the processed part and file as processed
7. Move on to the next file

Principles:
- Data should be atomic (one entity = one record)
- Categories should form a logical tree
- Use existing categories if suitable
- Category/data titles should be informative
- Make all entries in Russian"""

# Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
    MessagesPlaceholder("agent_scratchpad"),
])

# Create tools list
tools = [
    get_next_file_with_part,
    get_file_part,
    create_category,
    get_categories,
    create_data,
    mark_part_processed,
    mark_file_processed
]

# Create agent
agent = create_tool_calling_agent(model, tools, prompt)

# Create agent executor
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def process_files():
    """Process all unread files from Scanner API"""
    handler = RequestLoggingHandler()
    
    try:
        response = agent_executor.invoke(
            {"input": "Process all unread files from Scanner API"},
            config={"callbacks": [handler]}
        )
        return response
    except Exception as e:
        logger.error(f"Error processing files: {e}")
        return None

if __name__ == "__main__":
    process_files()