"""Logging configuration for the scanner agent."""
import logging
import sys
from typing import Any, Dict, Optional
import json

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ],
    force=True  # Force reconfiguration
)

logger = logging.getLogger("scanner_ai")
openrouter_logger = logging.getLogger("scanner_ai.openrouter")


def log_openrouter_request(method: str, url: str, headers: Optional[Dict[str, str]] = None, 
                          body: Optional[Any] = None):
    """Log OpenRouter API request."""
    log_data = {
        "type": "openrouter_request",
        "method": method,
        "url": url,
    }
    if headers:
        # Mask API key in headers
        safe_headers = headers.copy()
        if "authorization" in safe_headers:
            safe_headers["authorization"] = "Bearer ***"
        log_data["headers"] = safe_headers
    if body:
        log_data["body"] = body
    
    openrouter_logger.info(f"OpenRouter Request: {json.dumps(log_data, indent=2, ensure_ascii=False)}")


def log_openrouter_response(status_code: int, headers: Optional[Dict[str, str]] = None,
                           body: Optional[Any] = None, duration_ms: Optional[float] = None):
    """Log OpenRouter API response."""
    log_data = {
        "type": "openrouter_response",
        "status_code": status_code,
    }
    if headers:
        log_data["headers"] = dict(headers)
    if body:
        log_data["body"] = body
    if duration_ms:
        log_data["duration_ms"] = round(duration_ms, 2)
    
    openrouter_logger.info(f"OpenRouter Response: {json.dumps(log_data, indent=2, ensure_ascii=False)}")
