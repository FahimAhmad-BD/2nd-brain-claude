# MCP Server — Deployment Guide

The server runs on Hugging Face Spaces as a Docker container. Follow the main [Setup Guide](../docs/setup-guide.md) for complete deployment instructions.

---

## Files

| File | Purpose |
|------|---------|
| `app.py` | FastAPI server with four MCP tool endpoints |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container configuration for Hugging Face Spaces |
| `README.md` | This file (shown as Space description) |

---

## Environment Variables (Secrets)

Three secrets must be set in Hugging Face Space Settings before deployment:

| Secret | Description |
|--------|-------------|
| `GDRIVE_VAULT_FOLDER_ID` | Google Drive folder ID of your vault root |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Full JSON content of your service account key file |
| `MCP_API_TOKEN` | 32-character random token for Bearer authentication |

---

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | None | Server health check |
| POST | `/tools/search_vault` | Bearer | Full-text vault search |
| POST | `/tools/get_note` | Bearer | Fetch note by name |
| POST | `/tools/get_linked_notes` | Bearer | Fetch note and wikilinked notes |
| POST | `/tools/list_recent_updates` | Bearer | List recently modified notes |
| GET | `/mcp-manifest` | None | MCP tool manifest |

---

## Request Format

All tool endpoints accept JSON POST requests:

```json
// search_vault
{"query": "your search terms", "max_results": 5}

// get_note
{"note_name": "Note Name Here"}

// get_linked_notes
{"note_name": "Note Name Here", "depth": 1}

// list_recent_updates
{"days": 7}
```

All tool endpoints require:
```
Authorization: Bearer YOUR_API_TOKEN
Content-Type: application/json
```

---

## Deploying to a Different Platform

The server is standard FastAPI and can be deployed anywhere that runs Docker containers.

Required environment variables remain the same. Change the port in the Dockerfile if needed (Hugging Face Spaces uses 7860).

For non-HF deployments, update the `SERVER_URL` in `proxy/vault_proxy.py` to match your new deployment URL.
