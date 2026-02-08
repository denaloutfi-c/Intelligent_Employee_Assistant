from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any, Literal


class AgentDecision(BaseModel):

    thought_process: str = Field(
        ..., description="Brief reasoning about the user's request and current state."
    )
    next_step: Literal["ASK_USER", "CONFIRM_ACTION", "EXECUTE", "REJECT", "CHAT"] = (
        Field(..., description="The next immediate action the system should take.")
    )

    current_intent: Optional[str] = Field(
        None, description="The identified intent (e.g., 'REQUEST_LEAVE')."
    )
    extracted_params: Dict[str, Any] = Field(
        default_factory=dict,
        description="Parameters extracted from the conversation so far.",
    )
    missing_params: List[str] = Field(
        default_factory=list, description="List of parameters that are still needed."
    )

    reply_message: str = Field(
        ..., description="The text response to show to the user."
    )


class UserSession(BaseModel):

    user_id: str
    current_intent: Optional[str] = None
    collected_params: Dict[str, Any] = Field(default_factory=dict)
    status: Literal["IDLE", "COLLECTING", "WAITING_CONFIRMATION"] = "IDLE"
