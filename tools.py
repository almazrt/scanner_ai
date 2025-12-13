import os
import httpx
import json
from typing import Optional, Dict, Any

# Load environment variables
SCANNER_API_BASE_URL = os.getenv("SCANNER_API_BASE_URL", "http://localhost:8000")

# Create a shared HTTP client
client = httpx.Client()

def get_next_file_with_part() -> Optional[Dict[Any, Any]]:
    """
    Get the next file with an unprocessed part.
    Returns file information with the next part to process.
    """
    try:
        response = client.get(f"{SCANNER_API_BASE_URL}/files/next")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error getting next file: {e}")
        return None

def get_file_part(file_id: int, part_index: int) -> Optional[Dict[Any, Any]]:
    """
    Get the content of a specific file part.
    
    Args:
        file_id: ID of the file
        part_index: Index of the part
        
    Returns:
        File part information including content
    """
    try:
        response = client.get(f"{SCANNER_API_BASE_URL}/files/{file_id}/parts/{part_index}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error getting file part {part_index} for file {file_id}: {e}")
        return None

def create_category(title: str, parent_id: int = 0) -> Optional[Dict[Any, Any]]:
    """
    Create a new category.
    
    Args:
        title: Title of the category
        parent_id: Parent category ID (0 for root categories)
        
    Returns:
        Created category information
    """
    try:
        response = client.post(
            f"{SCANNER_API_BASE_URL}/categories/",
            json={"title": title, "parent_id": parent_id}
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error creating category '{title}': {e}")
        return None

def get_categories() -> Optional[list]:
    """
    Get all existing categories.
    
    Returns:
        List of categories
    """
    try:
        response = client.get(f"{SCANNER_API_BASE_URL}/categories/")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error getting categories: {e}")
        return None

def create_data(title: str, category_id: int, data: str) -> Optional[Dict[Any, Any]]:
    """
    Save data to the database.
    
    Args:
        title: Title of the data entry
        category_id: ID of the category to associate with
        data: The actual data content
        
    Returns:
        Created data information
    """
    try:
        response = client.post(
            f"{SCANNER_API_BASE_URL}/data/",
            json={"title": title, "category_id": category_id, "data": data}
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error creating data '{title}': {e}")
        return None

def mark_part_processed(file_id: int, part_index: int) -> Optional[Dict[Any, Any]]:
    """
    Mark a file part as processed.
    
    Args:
        file_id: ID of the file
        part_index: Index of the part
        
    Returns:
        Updated file part information
    """
    try:
        response = client.post(f"{SCANNER_API_BASE_URL}/files/{file_id}/parts/{part_index}/processed")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error marking part {part_index} of file {file_id} as processed: {e}")
        return None

def mark_file_processed(file_id: int) -> Optional[Dict[Any, Any]]:
    """
    Mark a file as processed.
    
    Args:
        file_id: ID of the file
        
    Returns:
        Updated file information
    """
    try:
        response = client.post(f"{SCANNER_API_BASE_URL}/files/{file_id}/processed")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        print(f"Error marking file {file_id} as processed: {e}")
        return None