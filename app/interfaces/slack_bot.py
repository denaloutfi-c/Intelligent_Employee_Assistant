import logging
from typing import Dict, List, Any
from slack_bolt.async_app import AsyncApp
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from core.context import UserContext
from interfaces.api_client import APIClient
from app.ai.bot_agent import agent
from app.ai.deps import AgentDeps
from pydantic_ai.messages import ModelMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SlackInterface:
    def __init__(self, app_token: str, bot_token: str, api_client: APIClient):
        self.app = AsyncApp(token=bot_token)
        self.app_token = app_token
        self.api_client = api_client

        self.sessions: Dict[str, List[ModelMessage]] = {}

        self.register_listeners()

    def resolve_context(self, slack_user_id: str) -> UserContext:
        employee = self.api_client.get_employee_by_slack_id(slack_user_id)
        if not employee:
            logger.warning(
                f"Unmapped Slack User: {slack_user_id}. Using default context."
            )
            return UserContext(
                user_id=None, role="employee", department_id=None, manager_id=None
            )
        return UserContext(
            user_id=employee["id"],
            role=employee.get("role", "employee"),
            department_id=employee.get("department_id", None),
            manager_id=employee.get("manager_id"),
        )

    async def process_message(self, text: str, user_slack_id: str, say):
        """
        Process an incoming message using Pydantic AI Agent.
        """
        try:
            logger.info(f"Received message from {user_slack_id}: {text}")

            context = self.resolve_context(user_slack_id)

            deps = AgentDeps(api_client=self.api_client, user_context=context)

            history = self.sessions.get(user_slack_id, [])

            result = await agent.run(text, deps=deps, message_history=history)

            logger.info(f"Agent execution completed. Result type: {type(result)}")
            logger.info(f"Result attributes: {dir(result)}")

            self.sessions[user_slack_id] = result.all_messages()

            response_text = str(result.output)
            await say(response_text)

        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await say(f"I encountered an error processing your request")

    def register_listeners(self):
        @self.app.message()
        async def handle_message(message, say):
            await self.process_message(message.get("text"), message.get("user"), say)

    async def start(self):
        handler = AsyncSocketModeHandler(self.app, self.app_token)
        await handler.start_async()
