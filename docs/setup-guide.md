# Complete Setup Guide

**Estimated time: 30 to 60 minutes**

Follow every step in order. Do not skip steps.

---

## Overview

You will complete six stages:

1. Set up Google Cloud credentials
2. Share your vault folder with the service account
3. Deploy the MCP server to Hugging Face Spaces
4. Set up the local proxy on your PC
5. Configure Claude Desktop
6. Test the connection

---

## Stage 1: Google Cloud Credentials

### Step 1.1: Create a Google Cloud project

Go to [console.cloud.google.com](https://console.cloud.google.com)

Click the project dropdown at the top, click New Project. Name it anything, for example `my-vault-mcp`. Click Create.

### Step 1.2: Enable the Google Drive API

In your new project, go to APIs and Services, click Enable APIs and Services, search for Google Drive API, click it, click Enable.

### Step 1.3: Create a service account

Go to IAM and Admin, click Service Accounts, click Create Service Account.

Name it `vault-reader`. Click Create and Continue. Skip the role assignment. Click Done.

### Step 1.4: Generate a JSON key

Click on the service account you just created. Go to the Keys tab. Click Add Key, Create New Key, select JSON, click Create.

A JSON file downloads to your PC. Save it somewhere safe. You will need it in Stage 3.

**This file is your credential. Never share it publicly.**

Note the service account email address. It looks like:
`vault-reader@your-project-id.iam.gserviceaccount.com`

You need this email in Stage 2.

---

## Stage 2: Share Your Vault Folder

Open Google Drive in your browser. Navigate to your Obsidian vault folder.

Right-click the vault folder, click Share. Paste the service account email address. Set permission to Viewer (read only). Click Send.

The service account can now read files in your vault folder only.

**Find your vault folder ID:**

Open the vault folder in Google Drive. Look at the URL:
`https://drive.google.com/drive/folders/YOUR_FOLDER_ID_HERE`

The long string after `/folders/` is your vault folder ID. Copy it and save it somewhere. You need it in Stage 3.

---

## Stage 3: Deploy to Hugging Face Spaces

### Step 3.1: Create a Hugging Face account

Go to [huggingface.co](https://huggingface.co) and sign up. Free, no credit card.

Note your username. It becomes part of your server URL.

### Step 3.2: Generate your API token

Go to [random.org/strings/?num=1&len=32&digits=on&upperalpha=on&loweralpha=on&unique=on&format=plain&rnd=new](https://www.random.org/strings/?num=1&len=32&digits=on&upperalpha=on&loweralpha=on&unique=on&format=plain&rnd=new)

Copy the 32-character string. Save it in a text file on your PC. You need it in Steps 3.4 and 4.2.

**This is your MCP API token. Never share it publicly.**

### Step 3.3: Create a new Space

Go to [huggingface.co/new-space](https://huggingface.co/new-space)

Fill in:
- Space name: `vault-mcp`
- SDK: Docker (click the Docker option, not Gradio)
- Template: Blank
- Hardware: CPU Basic (free)
- Visibility: Public

Click Create Space.

### Step 3.4: Add secrets to the Space

Go to your Space Settings tab. Scroll to Variables and secrets. Add these three secrets:

| Secret name | Value |
|-------------|-------|
| `GDRIVE_VAULT_FOLDER_ID` | Your vault folder ID from Stage 2 |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Full contents of the JSON file from Stage 1 |
| `MCP_API_TOKEN` | The 32-character token from Step 3.2 |

For `GOOGLE_SERVICE_ACCOUNT_JSON`, open the JSON file in Notepad, select all, copy, paste as the secret value.

### Step 3.5: Upload the server files

Go to your Space Files tab. Click Add file, Upload files.

Upload these four files from the `mcp_server/` folder of this repo:
- `app.py`
- `requirements.txt`
- `Dockerfile`
- `README.md`

Click Commit changes to main.

The Space will build automatically. Wait 2 to 3 minutes for the status to show green Running.

### Step 3.6: Verify the server is running

Open a new browser tab and go to:
`https://YOUR-USERNAME-vault-mcp.hf.space/health`

Replace `YOUR-USERNAME` with your Hugging Face username.

You should see:
```json
{"status": "online", "vault": "Personal Vault MCP Server"}
```

If you see this, the server is live. Continue to Stage 4.

---

## Stage 4: Set Up the Local Proxy

Claude Desktop requires a locally running process. The proxy script bridges Claude Desktop to your Hugging Face server.

### Step 4.1: Create the folder

Open Command Prompt (Windows key, type cmd, press Enter):

```
mkdir "C:\Users\YOUR_USERNAME\Claude"
```

Replace `YOUR_USERNAME` with your actual Windows username.

### Step 4.2: Save and configure vault_proxy.py

Copy `vault_proxy.py` from the `proxy/` folder of this repo.

Save it to: `C:\Users\YOUR_USERNAME\Claude\vault_proxy.py`

Open it in Notepad. Find line 7:
```python
API_TOKEN  = "YOUR_MCP_API_TOKEN_HERE"
```

Replace `YOUR_MCP_API_TOKEN_HERE` with your 32-character token from Step 3.2. Keep the quotes.

Also update line 6 with your Hugging Face server URL:
```python
SERVER_URL = "https://YOUR-USERNAME-vault-mcp.hf.space"
```

Save and close.

### Step 4.3: Test the proxy

Open Command Prompt and run:
```
python "C:\Users\YOUR_USERNAME\Claude\vault_proxy.py"
```

You should see a blinking cursor with no error. That means the proxy is running correctly.

Press Ctrl+C to stop it for now.

### Step 4.4: Set up auto-start

Open Command Prompt as Administrator (right-click Command Prompt, Run as administrator):

```
schtasks /create /tn "VaultMCPProxy" /tr "python C:\Users\YOUR_USERNAME\Claude\vault_proxy.py" /sc onlogon /ru YOUR_USERNAME /f
```

Replace `YOUR_USERNAME` with your actual Windows username in both places.

You should see: `SUCCESS: The scheduled task "VaultMCPProxy" has successfully been created.`

From now on the proxy starts automatically every time you log into Windows.

---

## Stage 5: Configure Claude Desktop

### Step 5.1: Find the config file

Open Command Prompt and run:
```
dir /s /b "C:\Users\YOUR_USERNAME\AppData" | findstr "claude_desktop_config"
```

Use the path that contains `LocalCache\Roaming\Claude\claude_desktop_config.json`

### Step 5.2: Edit the config file

Open the config file in Notepad.

Add the `mcpServers` block before the final closing brace. If the file already has content, add a comma after the last item and then add:

```json
"mcpServers": {
  "my-vault": {
    "command": "python",
    "args": ["C:\\Users\\YOUR_USERNAME\\Claude\\vault_proxy.py"]
  }
}
```

Replace `YOUR_USERNAME` with your actual Windows username.

If the file is empty or only contains `{}`, replace the entire contents with:

```json
{
  "mcpServers": {
    "my-vault": {
      "command": "python",
      "args": ["C:\\Users\\YOUR_USERNAME\\Claude\\vault_proxy.py"]
    }
  }
}
```

Save and close.

### Step 5.3: Restart Claude Desktop

Right-click the Claude icon in the system tray (bottom right of taskbar). Click Quit.

Reopen Claude Desktop from the Start menu.

If the connection is working, Claude Desktop will open with no error messages.

---

## Stage 6: Test the Connection

Open a new chat in Claude Desktop and type:

```
Use my-vault to get_note "Dashboard"
```

If Claude returns the content of your Dashboard note, everything is working correctly.

Test search:
```
Use my-vault to search for "meeting notes project"
```

Claude should return matching notes from your vault with snippets.

**Setup is complete.**

---

## Saving Your Configuration

Save the following in a secure note or text file:

- Hugging Face username and Space name
- Server URL: `https://YOUR-USERNAME-vault-mcp.hf.space`
- Vault folder ID
- API token (32-character string)
- vault_proxy.py location on your PC
- Claude Desktop config file location

You need these if you reinstall Windows or set up on another PC.

---

## Next Steps

- [Usage Guide](usage-guide.md) — how to get the most out of the four tools
- [Troubleshooting](troubleshooting.md) — if something is not working
