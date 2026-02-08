from dataclasses import dataclass
from interfaces.api_client import APIClient
from core.context import UserContext

@dataclass
class AgentDeps:
    api_client: APIClient
    user_context: UserContext
