# Building a Local GitHub MCP Server

*A step-by-step installation guide for connecting a custom Python MCP server to Claude Desktop*

**Audience:** Developers setting up a local MCP integration for GitHub

---

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Step 1: Set Up the Environment](#step-1-set-up-the-environment)
- [Step 2: Write the MCP Server Code](#step-2-write-the-mcp-server-code)
- [Step 3: Test and Run the Server Locally](#step-3-test-and-run-the-server-locally)
- [Step 4: Connect the Server to Claude Desktop](#step-4-connect-the-server-to-claude-desktop)
- [Troubleshooting](#troubleshooting)

---

## Overview

This guide walks through setting up a custom, locally-run MCP (Model Context Protocol) server that exposes GitHub repository data — such as file listings and pull requests — as tools an LLM client like Claude Desktop can call directly. The server runs on your machine and communicates with Claude Desktop over standard input/output.

> **Estimated time:** 15–20 minutes, assuming Python is already installed.

## Prerequisites

Before starting, make sure you have the following ready:

- Python 3.10 or later installed.
- A GitHub Personal Access Token (PAT). Generate one via GitHub → Settings → Developer Settings → Personal access tokens (fine-grained or classic). The token needs permission to read repository contents and pull requests.
- Claude Desktop installed, for connecting the server to an LLM client.

## Step 1: Set Up the Environment

The recommended open-source tool for managing modern Python environments is uv by Astral, which is exceptionally fast and handles virtual environments automatically. Standard pip works perfectly fine too, and is what this guide uses below.

You will install two dependencies: `mcp` (the protocol SDK) and `requests` (for calling the GitHub API).

### 1.1 Initialize the project directory

```bash
# Initialize a new project directory
mkdir github-mcp-server
cd github-mcp-server
```

### 1.2 Create a virtual environment

```bash
# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate
```

> **Note:** On Windows, activate with `.venv\Scripts\activate` instead.

### 1.3 Install dependencies

```bash
# Install dependencies
pip install "mcp[cli]" requests
```

## Step 2: Write the MCP Server Code

Create a file named `server.py` inside the project directory. This server uses FastMCP, which automatically turns plain Python functions into LLM-callable tools — no manual protocol handling required.

At minimum, the server should define the tools you want exposed (for example, listing repository files and listing pull requests) and use your `GITHUB_TOKEN` environment variable to authenticate requests to the GitHub API.

## Step 3: Test and Run the Server Locally

MCP servers communicate using standard input/output (stdio) rather than a browser interface. You don't interact with them directly; instead, an AI client launches the server process for you.

### 3.1 Export your GitHub token

Set the token in your local terminal session before testing:

```bash
# On macOS / Linux
export GITHUB_TOKEN="your_actual_github_token_here"

# On Windows (Command Prompt)
set GITHUB_TOKEN=your_actual_github_token_here

# On Windows (PowerShell)
$env:GITHUB_TOKEN="your_actual_github_token_here"
```

### 3.2 Inspect with the MCP CLI

The MCP Python package includes a built-in development inspector. It launches a local web UI where you can view and test your server before connecting it to an actual LLM client.

```bash
mcp dev server.py
```

This starts a local URL, typically `http://localhost:5173`. Open it in your browser and you'll see your tools listed — for example, `list_repository_files` and `list_pull_requests` — where you can supply parameters (such as `owner: encode`, `repo: httpx`) and test live GitHub responses.

## Step 4: Connect the Server to Claude Desktop

To let Claude consume these local tools, you need to tell Claude Desktop how to launch your script.

### 4.1 Open the Claude Desktop configuration file

| Platform | Configuration file path |
|----------|--------------------------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |

### 4.2 Add your server configuration

Add your custom Python server under the `mcpServers` block. Use absolute paths to your virtual environment's Python executable and your script.

```json
{
    "mcpServers": {
        "my-github-server": {
            "command": "/absolute/path/to/github-mcp-server/.venv/bin/python",
            "args": [
                "/absolute/path/to/github-mcp-server/server.py"
            ],
            "env": {
                "GITHUB_TOKEN": "your_actual_github_token_here"
            }
        }
    }
}
```

> **Windows note:** Replace forward slashes with double backslashes (`\\`) in paths, and point to `.venv\\Scripts\\python.exe` instead of the macOS/Linux path.

### 4.3 Restart Claude Desktop

Restart the application. A small tool/plug icon will appear in the chat bar, indicating the server connected successfully. You can now type a natural prompt such as:

> **Try it:** "Check the open pull requests for the repository encode/httpx and tell me what the latest files look like in the root folder."

## Troubleshooting

- **Tool/plug icon missing in Claude Desktop** — double-check that the paths in `claude_desktop_config.json` are absolute, not relative, and that the JSON is valid.
- **Authentication errors** — confirm `GITHUB_TOKEN` is set correctly in the `env` block and that the token has repository contents and pull request read permissions.
- **Server doesn't appear in the inspector** — verify the virtual environment is activated and that `mcp[cli]` and `requests` installed without errors.
- **Windows path issues** — remember to escape backslashes (`\\`) and use the `Scripts\\python.exe` path inside the virtual environment.
