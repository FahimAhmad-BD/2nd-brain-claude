import os
import json
import re
from typing import Optional
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

VAULT_FOLDER_ID = os.environ.get("GDRIVE_VAULT_FOLDER_ID", "")
API_TOKEN       = os.environ.get("MCP_API_TOKEN", "")
SERVICE_ACCOUNT = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "")
SCOPES          = ["https://www.googleapis.com/auth/drive.readonly"]

app = FastAPI(title="Personal Vault MCP Server", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    if not API_TOKEN:
        raise HTTPException(status_code=500, detail="MCP_API_TOKEN not configured")
    if credentials.credentials != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid API token")
    return credentials.credentials

def get_drive_service():
    if not SERVICE_ACCOUNT:
        raise HTTPException(status_code=500, detail="GOOGLE_SERVICE_ACCOUNT_JSON not configured")
    try:
        sa_info = json.loads(SERVICE_ACCOUNT)
        creds = service_account.Credentials.from_service_account_info(sa_info, scopes=SCOPES)
        return build("drive", "v3", credentials=creds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Drive auth failed: {str(e)}")

def read_file_content(service, file_id):
    try:
        content = service.files().get_media(fileId=file_id).execute()
        return content.decode("utf-8") if isinstance(content, bytes) else content
    except HttpError as e:
        return f"[Error reading file: {str(e)}]"

def extract_wikilinks(content):
    return re.findall(r'\[\[([^\]|#]+)(?:\|[^\]]*)?\]\]', content)

def drive_search_md(service, query_text, max_results=5):
    """
    Use Drive fullText search to find matching .md files fast.
    Drive indexes file content so this is a single API call.
    """
    escaped = query_text.replace("'", "\\'")
    q = (
        f"fullText contains '{escaped}' "
        f"and mimeType != 'application/vnd.google-apps.folder' "
        f"and trashed = false "
        f"and name contains '.md'"
    )
    try:
        response = service.files().list(
            q=q,
            fields="files(id, name, modifiedTime)",
            pageSize=max_results,
            spaces="drive",
        ).execute()
        return response.get("files", [])
    except HttpError as e:
        return []

def find_note_by_name(service, note_name):
    """Find a specific note by name using Drive search."""
    escaped = note_name.replace("'", "\\'").replace(".md", "")
    q = (
        f"name contains '{escaped}' "
        f"and mimeType != 'application/vnd.google-apps.folder' "
        f"and trashed = false "
        f"and name contains '.md'"
    )
    try:
        response = service.files().list(
            q=q,
            fields="files(id, name, modifiedTime)",
            pageSize=10,
            spaces="drive",
        ).execute()
        files = response.get("files", [])
        if not files:
            return None
        # Prefer exact match
        target = escaped.lower()
        for f in files:
            if f["name"].lower().replace(".md", "") == target:
                return f
        return files[0]
    except HttpError:
        return None

def list_recent_md_files(service, days):
    """List .md files modified in the last N days using Drive query."""
    from datetime import datetime, timezone, timedelta
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    q = (
        f"modifiedTime > '{cutoff}' "
        f"and mimeType != 'application/vnd.google-apps.folder' "
        f"and trashed = false "
        f"and name contains '.md'"
    )
    try:
        response = service.files().list(
            q=q,
            fields="files(id, name, modifiedTime)",
            pageSize=50,
            orderBy="modifiedTime desc",
            spaces="drive",
        ).execute()
        return response.get("files", [])
    except HttpError:
        return []

class SearchRequest(BaseModel):
    query: str
    max_results: Optional[int] = 5

class NoteRequest(BaseModel):
    note_name: str

class LinkedNotesRequest(BaseModel):
    note_name: str
    depth: Optional[int] = 1

class RecentUpdatesRequest(BaseModel):
    days: Optional[int] = 7

@app.get("/health")
def health():
    return {"status": "online", "vault": "Personal Vault MCP Server"}

@app.post("/tools/search_vault")
def search_vault(req: SearchRequest, token: str = Depends(verify_token)):
    """
    Uses Drive fullText index for fast search.
    Single API call instead of reading all files.
    """
    service = get_drive_service()
    files = drive_search_md(service, req.query, req.max_results)

    results = []
    for f in files:
        content = read_file_content(service, f["id"])
        # Extract snippet around query term
        query_lower = req.query.lower()
        content_lower = content.lower()
        idx = content_lower.find(query_lower.split()[0])
        if idx == -1:
            idx = 0
        start = max(0, idx - 150)
        end = min(len(content), idx + 400)
        snippet = content[start:end].strip()

        results.append({
            "note_name": f["name"].replace(".md", ""),
            "file_id": f["id"],
            "snippet": snippet,
            "modified": f.get("modifiedTime", ""),
        })

    return {
        "query": req.query,
        "total_matches": len(results),
        "results": results,
    }

@app.post("/tools/get_note")
def get_note(req: NoteRequest, token: str = Depends(verify_token)):
    service = get_drive_service()
    matched = find_note_by_name(service, req.note_name)

    if not matched:
        raise HTTPException(status_code=404, detail=f"Note '{req.note_name}' not found in vault")

    content = read_file_content(service, matched["id"])
    wikilinks = extract_wikilinks(content)

    return {
        "note_name": matched["name"].replace(".md", ""),
        "file_id": matched["id"],
        "modified": matched.get("modifiedTime", ""),
        "content": content,
        "wikilinks": wikilinks,
    }

@app.post("/tools/get_linked_notes")
def get_linked_notes(req: LinkedNotesRequest, token: str = Depends(verify_token)):
    service = get_drive_service()

    def fetch_note(name):
        f = find_note_by_name(service, name)
        if not f:
            return None
        content = read_file_content(service, f["id"])
        return {
            "note_name": f["name"].replace(".md", ""),
            "content": content,
            "wikilinks": extract_wikilinks(content),
        }

    root = fetch_note(req.note_name)
    if not root:
        raise HTTPException(status_code=404, detail=f"Note '{req.note_name}' not found")

    linked_notes = {}
    to_fetch = set(root["wikilinks"])
    fetched = {root["note_name"].lower()}
    current_depth = 0

    while to_fetch and current_depth < req.depth:
        next_round = set()
        for link in to_fetch:
            if link.lower() in fetched:
                continue
            note = fetch_note(link)
            if note:
                linked_notes[note["note_name"]] = note
                fetched.add(note["note_name"].lower())
                if current_depth + 1 < req.depth:
                    next_round.update(note["wikilinks"])
        to_fetch = next_round
        current_depth += 1

    return {
        "root_note": root,
        "linked_notes": linked_notes,
        "total_notes_fetched": 1 + len(linked_notes),
    }

@app.post("/tools/list_recent_updates")
def list_recent_updates(req: RecentUpdatesRequest, token: str = Depends(verify_token)):
    service = get_drive_service()
    files = list_recent_md_files(service, req.days)

    return {
        "days": req.days,
        "total_updated": len(files),
        "notes": [
            {
                "note_name": f["name"].replace(".md", ""),
                "file_id": f["id"],
                "modified": f.get("modifiedTime", ""),
            }
            for f in files
        ],
    }

@app.get("/mcp-manifest")
def mcp_manifest():
    base_url = "https://YOUR-HF-USERNAME-vault-mcp.hf.space"
    return {
        "schema_version": "v1",
        "name": "my-vault",
        "description": "Personal Vault MCP Server",
        "tools": [
            {"name": "search_vault", "url": f"{base_url}/tools/search_vault", "method": "POST"},
            {"name": "get_note", "url": f"{base_url}/tools/get_note", "method": "POST"},
            {"name": "get_linked_notes", "url": f"{base_url}/tools/get_linked_notes", "method": "POST"},
            {"name": "list_recent_updates", "url": f"{base_url}/tools/list_recent_updates", "method": "POST"},
        ],
    }
