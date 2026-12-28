
import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_APP_ID = os.getenv("GITHUB_APP_ID")

GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

GITHUB_PRIVATE_KEY_PATH = os.getenv("GITHUB_PRIVATE_KEY_PATH")

GITHUB_INSTALLATION_ID = os.getenv("GITHUB_INSTALLATION_ID")

SMEE_URL = os.getenv("SMEE_URL")

GITHUB_REPOSITORY = os.getenv("GITHUB_REPOSITORY")