"""
API Client for Desktop Application
Handles all REST API communication with the Django backend
"""
import os
import requests
from typing import Optional, Dict, Any, Callable
import json


def get_default_api_url() -> str:
    """Get API URL from env or default to localhost."""
    return os.environ.get("EQUIPMENT_API_URL", "http://localhost:8000/api").rstrip("/")


class APIClient:
    """REST API client for communicating with the Django backend."""
    
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or get_default_api_url()).rstrip("/")
        self.token: Optional[str] = None
        self.user: Optional[Dict[str, Any]] = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with auth token if available."""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        return headers
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response and raise exceptions for errors."""
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = {"error": "Invalid response from server"}
        
        if response.status_code >= 400:
            error_msg = data.get("error", "Unknown error occurred")
            if isinstance(error_msg, dict):
                error_msg = str(error_msg)
            raise APIError(error_msg, response.status_code)
        
        return data
    
    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        Authenticate user and get token.
        
        Args:
            username: User's username
            password: User's password
            
        Returns:
            Dict with token and user info
        """
        response = requests.post(
            f"{self.base_url}/auth/login/",
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        data = self._handle_response(response)
        self.token = data.get("token")
        self.user = data.get("user")
        return data
    
    def guest_login(self) -> Dict[str, Any]:
        """Create guest user and get token. No credentials required."""
        response = requests.post(
            f"{self.base_url}/auth/guest/",
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        data = self._handle_response(response)
        self.token = data.get("token")
        self.user = data.get("user")
        return data
    
    def set_base_url(self, url: str):
        """Update API base URL (e.g. for deployed backend)."""
        self.base_url = url.rstrip("/")
    
    def logout(self):
        """Clear authentication state."""
        self.token = None
        self.user = None
    
    def upload_csv(self, file_path: str, progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Upload a CSV file.
        
        Args:
            file_path: Path to the CSV file
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dict with upload result and dataset info
        """
        headers = {}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.base_url}/upload/",
                files=files,
                headers=headers,
                timeout=60
            )
        
        return self._handle_response(response)
    
    def get_summary(self, dataset_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get dataset summary/analytics.
        
        Args:
            dataset_id: Optional dataset ID (uses latest if not provided)
            
        Returns:
            Dict with dataset analytics
        """
        params = {}
        if dataset_id:
            params["dataset_id"] = dataset_id
        
        response = requests.get(
            f"{self.base_url}/summary/",
            params=params,
            headers=self._get_headers(),
            timeout=10
        )
        
        return self._handle_response(response)
    
    def get_history(self) -> Dict[str, Any]:
        """
        Get list of recent datasets.
        
        Returns:
            Dict with datasets list
        """
        response = requests.get(
            f"{self.base_url}/history/",
            headers=self._get_headers(),
            timeout=10
        )
        
        return self._handle_response(response)
    
    def download_report(self, dataset_id: Optional[str] = None) -> bytes:
        """
        Download PDF report.
        
        Args:
            dataset_id: Optional dataset ID (uses latest if not provided)
            
        Returns:
            PDF file content as bytes
        """
        params = {}
        if dataset_id:
            params["dataset_id"] = dataset_id
        
        response = requests.get(
            f"{self.base_url}/report/",
            params=params,
            headers=self._get_headers(),
            timeout=30
        )
        
        if response.status_code >= 400:
            try:
                data = response.json()
                error_msg = data.get("error", "Failed to download report")
            except:
                error_msg = "Failed to download report"
            raise APIError(error_msg, response.status_code)
        
        return response.content
    
    @property
    def is_authenticated(self) -> bool:
        """Check if client is authenticated."""
        return self.token is not None


class APIError(Exception):
    """Custom exception for API errors."""
    
    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
    
    def __str__(self):
        return self.message


# Global API client instance
api_client = APIClient()
