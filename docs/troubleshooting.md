# Troubleshooting Guide

Every known issue with exact fixes.

---

## Diagnosing the Problem

Before anything else, run this sequence:

**Step 1: Test the proxy manually**

Open Command Prompt and run:
```
python "C:\Users\YOUR_USERNAME\Claude\vault_proxy.py"
```

Blinking cursor with no error: proxy is working. Go to Step 2.
Error message: see Proxy Errors section below.

**Step 2: Test the server**

Open a browser and go to:
`https://YOUR-USERNAME-vault-mcp.hf.space/health`

Returns `{"status": "online"}`: server is working. Go to Step 3.
Returns 404 or connection error: see Server Errors section below.

**Step 3: Test in Claude Desktop**

Open a new chat and type:
```
Use my-vault to get_note "Dashboard"
```

Returns note content: everything is working.
Error message: see Claude Desktop Errors section below.

---

## Proxy Errors

### SyntaxError: unicode escape

```
SyntaxError: (unicode error) 'unicodeescape' codec can't decode bytes
```

**Cause:** The vault_proxy.py file was saved with Unicode characters that Windows Python cannot read.

**Fix:** Re-download vault_proxy.py from the GitHub repo. Do not copy-paste from a browser or Word document. Download the raw file directly.

---

### python is not recognised

```
'python' is not recognized as an internal or external command
```

**Cause:** Python is not in your Windows PATH.

**Fix:** Reinstall Python from python.org. During installation check the box that says "Add Python to PATH." Restart Command Prompt after installation.

---

### No module named fastapi / google

```
ModuleNotFoundError: No module named 'fastapi'
```

**Cause:** This error should not appear for vault_proxy.py since it uses only Python standard library modules. If you see it, you may be running app.py locally instead of vault_proxy.py.

**Fix:** Confirm you are running vault_proxy.py, not app.py. Only vault_proxy.py runs locally. app.py runs on Hugging Face Spaces.

---

### Connection refused

```
urllib.error.URLError: <urlopen error [Errno 111] Connection refused>
```

**Cause:** The Hugging Face server is not reachable. Either the Space is not running or the URL in vault_proxy.py is wrong.

**Fix:** Check the SERVER_URL in vault_proxy.py line 6. It should be `https://YOUR-USERNAME-vault-mcp.hf.space`. Verify the Space is running at huggingface.co/spaces/YOUR-USERNAME/vault-mcp.

---

## Server Errors

### 404 on health check URL

**Cause:** Either the Space does not exist yet, is still building, or was set to Private visibility.

**Fix options:**
- Wait 2 to 3 minutes if you just deployed. The build takes time.
- Check Space visibility at huggingface.co/spaces/YOUR-USERNAME/vault-mcp > Settings. Change to Public if Private.
- Verify the Space name is exactly `vault-mcp` and your username is correct in the URL.

---

### Space shows red Error status

**Cause:** The Docker build failed or the app crashed on startup.

**Fix:** Go to your Space, click Logs tab, click Build to see the build log. Common causes:

Missing requirements: confirm all four files (app.py, requirements.txt, Dockerfile, README.md) are uploaded.

Wrong Python version: the Dockerfile uses Python 3.11. Do not change this.

Missing secrets: confirm all three secrets are added in Settings > Variables and secrets.

---

### 401 Unauthorized

**Cause:** The API token in vault_proxy.py does not match the MCP_API_TOKEN secret in Hugging Face.

**Fix:** Check both values. Open vault_proxy.py in Notepad and read line 7. Go to your HF Space Settings and check MCP_API_TOKEN. They must be identical including capitalisation.

---

### 500 Internal Server Error

**Cause:** Usually a misconfigured secret. The GOOGLE_SERVICE_ACCOUNT_JSON may be malformed.

**Fix:** Go to HF Space Settings, delete and re-add the GOOGLE_SERVICE_ACCOUNT_JSON secret. Open the original JSON file in Notepad, select all (Ctrl+A), copy, paste as the secret value. The value must start with `{` and end with `}`.

---

## Claude Desktop Errors

### MCP my-vault: Server disconnected

**Cause:** vault_proxy.py is not running.

**Fix:** Open Command Prompt and run:
```
python "C:\Users\YOUR_USERNAME\Claude\vault_proxy.py"
```
Leave the window open (blinking cursor). Restart Claude Desktop.

If this keeps happening after every restart, the auto-start scheduled task is not configured. See Stage 4 Step 4.4 in the setup guide.

---

### Could not attach to MCP server

**Cause:** vault_proxy.py exists but has a startup error, or the path in claude_desktop_config.json is wrong.

**Fix:** Run vault_proxy.py manually in Command Prompt and read the error. Also check the path in your config file matches exactly where vault_proxy.py is saved.

---

### Some MCP servers could not be loaded

**Cause:** The mcpServers block in claude_desktop_config.json has invalid JSON syntax.

**Fix:** Open the config file in Notepad. Check for:
- Missing commas between JSON properties
- Missing closing braces
- Backslashes in file paths must be doubled: `C:\\Users\\` not `C:\Users\`

Use a JSON validator at jsonlint.com to check your config file.

---

### get_note returns 404 Not Found

**Cause:** The note name does not match any file in the vault.

**Fix:** Use a shorter partial name. Examples:
- Instead of `Project Alpha Final Report March 2024.md` use `Project Alpha`
- Instead of the full note title, use 2 to 3 distinctive words from it

---

### search_vault times out

**Cause:** The Hugging Face Space may be slow to respond on the first call after inactivity.

**Fix:** Visit `https://YOUR-USERNAME-vault-mcp.hf.space/health` in your browser to wake the Space up. Wait 30 seconds. Try the search again.

If timeouts persist, check your vault folder contains only markdown files and no very large files (over 1MB). Large files slow Drive API responses.

---

### Vault data appears outdated

**Cause:** Changes made in Obsidian are not immediately reflected. The MCP server reads files live from Google Drive, but if your vault sync to Drive is delayed, Claude sees the older version.

**Fix:** Ensure your Obsidian vault is configured to sync to Google Drive automatically. Check the Google Drive app on your PC is running and syncing.

---

## Auto-Start Issues

### Proxy does not start on login

**Cause:** The scheduled task was not created or was deleted.

**Fix:** Open Command Prompt as Administrator and run:
```
schtasks /create /tn "VaultMCPProxy" /tr "python C:\Users\YOUR_USERNAME\Claude\vault_proxy.py" /sc onlogon /ru YOUR_USERNAME /f
```

To verify the task exists:
```
schtasks /query /tn "VaultMCPProxy"
```

---

### Proxy starts but Claude cannot connect

**Cause:** The proxy starts before Claude Desktop on login. This is usually fine but occasionally the timing causes a missed connection.

**Fix:** Quit Claude Desktop from the system tray and reopen it. This forces a fresh connection attempt.

---

## Getting Help

If you have an issue not covered here, open a GitHub issue at the repository with:

1. Your operating system and Python version (`python --version`)
2. The exact error message
3. Which step in the setup guide you reached before the error
4. The output of the manual proxy test
