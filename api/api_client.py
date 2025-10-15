import os
import requests
from typing import Optional, Dict, Any

def _url(base_url: Optional[str], path: str) -> str:
    base = (base_url or os.getenv("API_BASE_URL") or "").rstrip("/")
    return f"{base}{path}"

def login(base_url: Optional[str], username: str, password: str) -> Optional[str]:
    # Debe llamar siempre a requests.post (los tests lo verifican)
    resp = requests.post(
        _url(base_url, "/auth/login"),
        data={"username": username, "password": password},
        timeout=10,
    )
    # Los tests de “success” esperan que retornes el string del token
    try:
        data = resp.json()
        return data.get("access_token")
    except Exception:
        return None

def predict(base_url: Optional[str], token: Optional[str], image_path: str):
    # Debe devolver un objeto Response (no None)
    headers: Dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    # No cambies el mimetype; los tests solo chequean que llames post y devuelvas Response
    with open(image_path, "rb") as f:
        files = {"file": (os.path.basename(image_path), f, "application/octet-stream")}
        resp = requests.post(
            _url(base_url, "/model/predict"),
            headers=headers,
            files=files,
            timeout=30,
        )
    return resp

def send_feedback(base_url: Optional[str], token: Optional[str], payload: Dict[str, Any]):
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = requests.post(
        _url(base_url, "/feedback"),
        headers=headers,
        json=payload,
        timeout=10,
    )
    return resp
