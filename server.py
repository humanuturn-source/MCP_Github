import os
import sys
from typing import List, Dict, Any
import requests
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("GitHub Local Assistant")

# Retrieve GitHub Token from environment variables
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

def get_headers() -> Dict[str, str]:
    """Helper to generate headers for GitHub API requests."""
    if not GITHUB_TOKEN:
        print("Error: GITHUB_TOKEN environment variable is not set.", file=sys.stderr)
        return {"Accept": "application/vnd.github+json"}
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }

@mcp.tool()
def create_pull_request(repo: str, title: str, head: str, base: str, owner: str = "Test", body: str = "") -> str:
    """
    Creates a new pull request in a specified GitHub repository.

    :param repo: The name of the repository.
    :param title: The title of the new pull request.
    :param head: The name of the branch where your changes are implemented (e.g., 'feature-branch').
    :param base: The name of the branch you want your changes pulled into (e.g., 'main' or 'master').
    :param owner: The GitHub username or organization name. Defaults to 'Test'.
    :param body: The contents/description of the pull request. Optional.
    """
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    payload = {
        "title": title,
        "head": head,
        "base": base,
    }
    if body:
        payload["body"] = body

    try:
        response = requests.post(url, headers=get_headers(), json=payload)
        if response.status_code != 201:
            return f"Error creating Pull Request: {response.status_code} - {response.json().get('message')}"
            
        pr_data = response.json()
        return f"Pull Request successfully created!\nLink: {pr_data.get('html_url')}\nPR Number: #{pr_data.get('number')}"
    except Exception as e:
        return f"An error occurred while creating the PR: {str(e)}"

@mcp.tool()
def search_commit_messages(query: str, page: int = 1, per_page: int = 30, sort: str = "author-date", order: str = "desc") -> str:
    """
    Searches commit messages across GitHub repositories using a query string.

    :param query: The search keywords or qualifiers (e.g., "fix bug", "repo:owner/repo keyword").
    :param page: Page number of the results to fetch. Default is 1.
    :param per_page: Number of results per page (max 100). Default is 30.
    :param sort: The property to sort the results by. Can be 'author-date' or 'committer-date'. Default is 'author-date'.
    :param order: The sort order. Options are 'asc' or 'desc'. Default is 'desc'.
    """
    url = "https://api.github.com/search/commits"
    params = {
        "q": query,
        "page": page,
        "per_page": per_page,
        "sort": sort,
        "order": order
    }
    
    try:
        response = requests.get(url, headers=get_headers(), params=params)
        if response.status_code != 200:
            return f"Error searching commits: {response.status_code} - {response.json().get('message')}"
            
        data = response.json()
        total_count = data.get("total_count", 0)
        items = data.get("items", [])
        
        if not items:
            return f"No commits found matching query: '{query}'."
            
        result = [f"Found {total_count} commits matching '{query}' (Showing page {page}):"]
        for item in items:
            repo_name = item.get("repository", {}).get("full_name", "Unknown Repo")
            sha_short = item.get("sha", "")[:7]
            commit_msg = item.get("commit", {}).get("message", "").split('\n')[0]
            author = item.get("commit", {}).get("author", {}).get("name", "Unknown Author")
            url = item.get("html_url", "")
            
            result.append(f"  [{repo_name}] {sha_short} by {author}: {commit_msg} -> {url}")
            
        return "\n".join(result)
    except Exception as e:
        return f"An error occurred: {str(e)}"

@mcp.tool()
def list_user_repositories(repo_type: str = "all", sort: str = "full_name", page: int = 1, per_page: int = 30) -> str:
    """
    Lists all repositories for the currently authenticated user.

    :param repo_type: Limit repositories by type. Options are 'all', 'owner', 'public', 'private', 'member'. Default is 'all'.
    :param sort: The property to sort the results by. Options are 'created', 'updated', 'pushed', 'full_name'. Default is 'full_name'.
    :param page: Page number of the results to fetch. Default is 1.
    :param per_page: Number of results per page (max 100). Default is 30.
    """
    url = "https://api.github.com/user/repos"
    params = {
        "type": repo_type,
        "sort": sort,
        "page": page,
        "per_page": per_page
    }
    
    try:
        response = requests.get(url, headers=get_headers(), params=params)
        if response.status_code != 200:
            return f"Error fetching repositories: {response.status_code} - {response.json().get('message')}"
            
        repos = response.json()
        if not repos:
            return "No repositories found for the current user."
            
        result = [f"Repositories for the authenticated user (Page {page}):"]
        for repo in repos:
            privacy = "[PRIVATE]" if repo.get("private") else "[PUBLIC]"
            result.append(f"  {privacy} {repo['full_name']} -> {repo['html_url']}")
            
        return "\n".join(result)
    except Exception as e:
        return f"An error occurred: {str(e)}"

@mcp.tool()
def list_repository_files(repo: str, owner: str = "Test", path: str = "") -> str:
    """
    Lists files and directories in a specific path of a GitHub repository.

    :param repo: The repository name (e.g., "Hello-World").
    :param owner: The GitHub username or organization (defaults to "human-uturn").
    :param path: The directory path within the repo (defaults to root "").
    """
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    
    try:
        response = requests.get(url, headers=get_headers())
        if response.status_code != 200:
            return f"Error fetching repository files: {response.status_code} - {response.json().get('message')}"
        
        items = response.json()
        if not isinstance(items, list):
            return "The specified path is a file, not a directory."
            
        result = [f"Contents of {owner}/{repo}/{path or 'root'}:"]
        for item in items:
            item_type = "[DIR]" if item["type"] == "dir" else "[FILE]"
            result.append(f"  {item_type} {item['name']}")
            
        return "\n".join(result)
    except Exception as e:
        return f"An error occurred: {str(e)}"

@mcp.tool()
def list_pull_requests(repo: str, owner: str = "Test", state: str = "open") -> str:
    """
    Fetches a list of pull requests for a given repository.

    :param repo: The repository name.
    :param owner: The GitHub username or organization (defaults to "human-uturn").
    :param state: Filter PRs by state. Options are 'open', 'closed', or 'all'. Default is 'open'.
    """
    if state not in ["open", "closed", "all"]:
        return "Error: state must be 'open', 'closed', or 'all'."
        
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    params = {"state": state}
    
    try:
        response = requests.get(url, headers=get_headers(), params=params)
        if response.status_code != 200:
            return f"Error fetching Pull Requests: {response.status_code} - {response.json().get('message')}"
            
        prs = response.json()
        if not prs:
            return f"No {state} Pull Requests found for {owner}/{repo}."
            
        result = [f"{state.capitalize()} Pull Requests for {owner}/{repo}:"]
        for pr in prs:
            result.append(f"  #{pr['number']} {pr['title']} (by {pr['user']['login']}) -> {pr['html_url']}")
            
        return "\n".join(result)
    except Exception as e:
        return f"An error occurred: {str(e)}"

if __name__ == "__main__":
    # Run the server using standard input/output (stdio) transport
    mcp.run(transport="stdio")