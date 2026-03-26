import requests
from typing import Optional, Dict, Any

class LoginCoreClient:
    def __init__(self, base_url: str = "http://localhost:8000", api_version: str = "v1"):
        self.base_url = base_url.rstrip("/")
        self.api_version = api_version
        self.api_prefix = f"{self.base_url}/api/{self.api_version}"
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
    
    def _post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.api_prefix}/{endpoint}"
        headers = {}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
    
    def _get(self, endpoint: str) -> Dict[str, Any]:
        url = f"{self.api_prefix}/{endpoint}"
        headers = {}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    
    def register(self, username: str, email: str, password: str, full_name: Optional[str] = None) -> Dict[str, Any]:
        data = {"username": username, "email": email, "password": password}
        if full_name:
            data["full_name"] = full_name
        return self._post("auth/register", data)
    
    def login(self, username_or_email: str, password: str) -> Dict[str, Any]:
        data = {"username_or_email": username_or_email, "password": password}
        result = self._post("auth/login", data)
        self.access_token = result["access_token"]
        self.refresh_token = result["refresh_token"]
        return result
    
    def logout(self):
        if self.access_token:
            self._post("auth/logout", {})
            self.access_token = None
            self.refresh_token = None
    
    def get_profile(self) -> Dict[str, Any]:
        return self._get("users/me")
    
    def update_profile(self, **kwargs) -> Dict[str, Any]:
        return self._post("users/me", kwargs)
    
    def request_password_reset(self, email: str) -> Dict[str, Any]:
        return self._post("users/password/reset/request", {"email": email})
    
    def reset_password(self, token: str, new_password: str) -> Dict[str, Any]:
        return self._post("users/password/reset", {"token": token, "new_password": new_password})
