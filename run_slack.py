import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), "app"))
from core.db import DataBase
from core.logger import get_logger
from policies.policy_setup import policy
from interfaces.slack_bot import SlackInterface
from interfaces.api_client import APIClient

load_dotenv()

if os.getenv("AI_KEY"):
    os.environ["GOOGLE_API_KEY"] = os.getenv("AI_KEY")

SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
API_URL = os.getenv("API_URL", "http://localhost:8000")


logger = get_logger("run_slack")
logger.info(f"Connecting to API at {API_URL}...")
api_client = APIClient(API_URL)

logger.info("Starting Slack Bot (Pydantic AI Powered)...")
bot = SlackInterface(
    app_token=SLACK_APP_TOKEN, bot_token=SLACK_BOT_TOKEN, api_client=api_client
)

if __name__ == "__main__":
    import asyncio

    logger.info(f"#### Pydantic AI Agent Starting ####")
    asyncio.run(bot.start())
