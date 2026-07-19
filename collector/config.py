import os

# ==========================================================
# GitHub Personal Access Token
# ==========================================================

GITHUB_TOKEN = os.getenv(
    "GITHUB_TOKEN",
    "token",
)

# ==========================================================
# API
# ==========================================================

BASE_URL = "https://api.github.com"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28",
}

REQUEST_TIMEOUT = 30
MAX_RETRIES = 5
RETRY_DELAY = 3