import os
import logging
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import httpx
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from callbacks import RequestLoggingHandler
from http_logger import logged_send

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# API client for scanner_api
class ScannerAPIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.Client()
        # Apply the monkey patch for HTTP logging
        httpx.Client.send = logged_send
    
    def get_next_pending_file(self) -> Optional[Dict]:
        """Get the next pending file with its parts"""
        try:
            response = self.client.get(f"{self.base_url}/files/next")
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return None
            else:
                logger.error(f"Error getting next file: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Exception getting next file: {e}")
            return None
    
    def mark_file_as_processed(self, file_id: int) -> bool:
        """Mark a file as processed"""
        try:
            response = self.client.post(f"{self.base_url}/files/{file_id}/processed")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Exception marking file as processed: {e}")
            return False
    
    def mark_file_part_as_processed(self, file_id: int, part_index: int) -> bool:
        """Mark a file part as processed"""
        try:
            response = self.client.post(f"{self.base_url}/files/{file_id}/parts/{part_index}/processed")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Exception marking file part as processed: {e}")
            return False
    
    def get_categories(self) -> List[Dict]:
        """Get all categories"""
        try:
            response = self.client.get(f"{self.base_url}/categories/")
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error getting categories: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            logger.error(f"Exception getting categories: {e}")
            return []
    
    def create_category(self, title: str, parent_id: int = None) -> Optional[Dict]:
        """Create a new category"""
        try:
            payload = {"title": title}
            if parent_id is not None:
                payload["parent_id"] = parent_id
                
            response = self.client.post(f"{self.base_url}/categories/", json=payload)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error creating category: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Exception creating category: {e}")
            return None
    
    def create_data(self, title: str, category_id: int, data: str) -> Optional[Dict]:
        """Create a new data entry"""
        try:
            payload = {
                "title": title,
                "category_id": category_id,
                "data": data
            }
            response = self.client.post(f"{self.base_url}/data/", json=payload)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error creating data: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Exception creating data: {e}")
            return None

# Define tools for the agent
@tool
def analyze_content(content: str) -> Dict[str, Any]:
    """
    Analyze content to extract categories and topics.
    
    Args:
        content: The text content to analyze
        
    Returns:
        A dictionary with extracted categories and topics
    """
    # This is a simplified analysis - in a real implementation, 
    # you would use NLP techniques or an LLM to perform the analysis
    words = content.lower().split()
    word_count = {}
    
    for word in words:
        # Clean word from punctuation
        clean_word = ''.join(c for c in word if c.isalnum())
        if clean_word:
            word_count[clean_word] = word_count.get(clean_word, 0) + 1
    
    # Get top 5 most frequent words as potential categories
    sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
    top_words = [word for word, count in sorted_words[:5]]
    
    return {
        "potential_categories": top_words,
        "word_count": len(words),
        "character_count": len(content)
    }

@tool
def get_existing_categories() -> List[Dict]:
    """
    Get all existing categories from the system.
    
    Returns:
        A list of existing categories
    """
    api_client = ScannerAPIClient()
    return api_client.get_categories()

@tool
def create_new_category(title: str, parent_id: int = None) -> Optional[Dict]:
    """
    Create a new category.
    
    Args:
        title: The title of the category
        parent_id: The parent category ID (optional)
        
    Returns:
        The created category or None if failed
    """
    api_client = ScannerAPIClient()
    return api_client.create_category(title, parent_id)

@tool
def save_processed_data(title: str, category_id: int, data: str) -> Optional[Dict]:
    """
    Save processed data to the system.
    
    Args:
        title: The title of the data
        category_id: The category ID to associate with the data
        data: The actual data content
        
    Returns:
        The saved data entry or None if failed
    """
    api_client = ScannerAPIClient()
    return api_client.create_data(title, category_id, data)

def create_category_hierarchy(api_client: ScannerAPIClient, topics: List[str]) -> int:
    """
    Create a hierarchical category structure based on topics.
    
    Args:
        api_client: The API client
        topics: List of topics to create hierarchy for
        
    Returns:
        The ID of the most specific category
    """
    if not topics:
        # Create a default "General" category if no topics
        general_cat = api_client.create_category("General")
        return general_cat["id"] if general_cat else 1
    
    # Use the first topic as the main category
    main_topic = topics[0]
    
    # Check if main category already exists
    categories = api_client.get_categories()
    main_category = None
    for cat in categories:
        if cat["title"].lower() == main_topic.lower():
            main_category = cat
            break
    
    # Create main category if it doesn't exist
    if not main_category:
        main_category = api_client.create_category(main_topic)
        if not main_category:
            # Fallback to default category
            return 1
    
    # For simplicity, we're using just the main category
    # In a more complex implementation, you could create subcategories
    return main_category["id"]

def process_file_content(api_client: ScannerAPIClient, file_data: Dict) -> bool:
    """
    Process the content of a file and its parts.
    
    Args:
        api_client: The API client
        file_data: The file data containing parts
        
    Returns:
        True if processing was successful, False otherwise
    """
    try:
        # The API returns a dict with 'file' and 'next_part' keys
        file_info = file_data.get("file", {})
        file_id = file_info.get("id", 0)
        filename = file_info.get("filename", "Unknown")
        parts = file_data.get("next_part", [])
        
        if not parts:
            logger.info(f"No parts to process for file {file_id}")
            return True
            
        # If parts is a single object, convert to list
        if isinstance(parts, dict):
            parts = [parts]
            
        logger.info(f"Processing file {filename} with {len(parts)} parts")
        
        # Process each part
        for part in parts:
            part_index = part.get("part_index", 0)
            content = part.get("content", "")
            
            logger.info(f"Analyzing part {part_index} of file {file_id}")
            
            # Analyze the content to determine categories
            analysis_result = analyze_content(content)
            logger.info(f"Analysis result: {analysis_result}")
            
            # Create category hierarchy
            potential_categories = analysis_result.get("potential_categories", [])
            category_id = create_category_hierarchy(api_client, potential_categories)
            logger.info(f"Using category ID: {category_id}")
            
            # Save the data
            title = f"{filename} - Part {part_index}"
            saved_data = api_client.create_data(title, category_id, content)
            if saved_data:
                logger.info(f"Saved data for part {part_index}")
                
                # Mark part as processed
                if api_client.mark_file_part_as_processed(file_id, part_index):
                    logger.info(f"Marked part {part_index} as processed")
                else:
                    logger.warning(f"Failed to mark part {part_index} as processed")
            else:
                logger.error(f"Failed to save data for part {part_index}")
                return False
        
        # Mark file as processed
        if api_client.mark_file_as_processed(file_id):
            logger.info(f"Marked file {file_id} as processed")
        else:
            logger.warning(f"Failed to mark file {file_id} as processed")
            
        return True
        
    except Exception as e:
        logger.error(f"Error processing file content: {e}")
        return False

def main():
    """Main function to run the agent"""
    logger.info("Starting Scanner AI Agent")
    
    # Initialize API client
    api_client = ScannerAPIClient()
    
    # Initialize LLM
    model = ChatOllama(
        model="qwen3:8b",
        temperature=0.7,
        base_url="http://192.168.0.104:11434"
    )
    
    # Create tools
    tools = [analyze_content, get_existing_categories, create_new_category, save_processed_data]
    
    # Create agent
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="You are an AI assistant that analyzes text content, identifies categories, and organizes data systematically."
    )
    
    print("Starting agent invocation with detailed HTTP request logging...")
    handler = RequestLoggingHandler()
    
    # Process files continuously
    while True:
        # Get next pending file
        file_data = api_client.get_next_pending_file()
        
        if not file_data:
            logger.info("No more files to process. Exiting.")
            break
            
        # The API returns a dict with 'file' and 'next_part' keys
        file_info = file_data.get("file", {})
        filename = file_info.get("filename", "Unknown")
        file_id = file_info.get("id", 0)
        
        logger.info(f"Processing file: {filename} (ID: {file_id})")
        
        # For each part, we'll use the agent to analyze and categorize
        parts = file_data.get("next_part", [])
        # Convert single part to list
        if isinstance(parts, dict):
            parts = [parts]
        elif parts is None:
            parts = []
            
        for part in parts:
            part_index = part.get("part_index", 0)
            content = part.get("content", "")
            
            # Use the agent to analyze and process the content
            try:
                result = agent.invoke(
                    {"messages": [{"role": "user", "content": f"Analyze and categorize this content: {content}"}]},
                    config={"callbacks": [handler]}
                )
                logger.info(f"Agent result for part {part_index}: {result}")
            except Exception as e:
                logger.error(f"Error processing part {part_index} with agent: {e}")
        
        # Process the file content using our custom logic
        success = process_file_content(api_client, file_data)
        
        if success:
            logger.info(f"Successfully processed file {file_id}")
        else:
            logger.error(f"Failed to process file {file_id}")

if __name__ == "__main__":
    main()