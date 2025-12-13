"""API client for interacting with the scanner API."""
import requests
from typing import List, Optional, Dict, Any
from datetime import datetime
from config import API_BASE_URL
from logger import logger


class ScannerAPIClient:
    """Client for interacting with the scanner API."""
    
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url.rstrip('/')
        
    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make a GET request."""
        url = f"{self.base_url}{endpoint}"
        logger.debug(f"API GET Request: {url} with params: {params}")
        response = requests.get(url, params=params, timeout=30)
        logger.debug(f"API GET Response: {url} - Status: {response.status_code}")
        response.raise_for_status()
        return response.json()
    
    def _post(self, endpoint: str, json_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make a POST request."""
        url = f"{self.base_url}{endpoint}"
        logger.debug(f"API POST Request: {url} with data: {json_data}")
        response = requests.post(url, json=json_data, timeout=30)
        logger.debug(f"API POST Response: {url} - Status: {response.status_code}")
        response.raise_for_status()
        return response.json()
    
    # File operations
    def get_next_pending_file_with_part(self) -> Optional[Dict[str, Any]]:
        """Get the next pending file with its first unprocessed part."""
        try:
            return self._get("/files/next")
        except requests.exceptions.HTTPError as e:
            if hasattr(e.response, 'status_code') and e.response.status_code == 404:
                return None
            raise
        except requests.exceptions.RequestException:
            raise
    
    def get_file(self, file_id: int) -> Dict[str, Any]:
        """Get file by ID."""
        return self._get(f"/files/{file_id}")
    
    def mark_file_as_processed(self, file_id: int) -> Dict[str, Any]:
        """Mark file as processed."""
        return self._post(f"/files/{file_id}/processed")
    
    # File parts operations
    def get_file_parts(
        self,
        file_id: int,
        status: Optional[str] = None,
        part_index: Optional[int] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get file parts."""
        params = {"limit": limit, "offset": offset}
        if status:
            params["status"] = status
        if part_index is not None:
            params["part_index"] = part_index
        return self._get(f"/files/{file_id}/parts/", params=params)
    
    def get_file_part(self, file_id: int, part_index: int) -> Dict[str, Any]:
        """Get a specific file part."""
        return self._get(f"/files/{file_id}/parts/{part_index}")
    
    def mark_file_part_as_processed(self, file_id: int, part_index: int) -> Dict[str, Any]:
        """Mark file part as processed."""
        return self._post(f"/files/{file_id}/parts/{part_index}/processed")
    
    # Category operations
    def get_categories(
        self,
        include_deleted: bool = False,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get all categories."""
        params = {
            "include_deleted": include_deleted,
            "limit": limit,
            "offset": offset
        }
        return self._get("/categories/", params=params)
    
    def get_category(self, category_id: int) -> Dict[str, Any]:
        """Get category by ID."""
        return self._get(f"/categories/{category_id}")
    
    def get_category_tree(self, category_id: int) -> Dict[str, Any]:
        """Get category tree starting from category_id."""
        return self._get(f"/categories/{category_id}/tree")
    
    def create_category(self, title: str, parent_id: int = 0) -> Dict[str, Any]:
        """Create a new category."""
        return self._post("/categories/", json_data={
            "title": title,
            "parent_id": parent_id
        })
    
    # Data operations
    def create_data(self, title: str, category_id: int, data: str) -> Dict[str, Any]:
        """Create a new data record."""
        return self._post("/data/", json_data={
            "title": title,
            "category_id": category_id,
            "data": data
        })
    
    def get_data_list(
        self,
        category_id: Optional[int] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get data records."""
        params = {"limit": limit, "offset": offset}
        if category_id:
            params["category_id"] = category_id
        return self._get("/data/", params=params)
