from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class Email(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    folder: str = "INBOX"
    is_read: bool = False
    timestamp: str


class Observation(BaseModel):
    emails: List[Email] = Field(description="List of emails visible to the agent in the current context.")
    current_folder: str = Field(description="The folder currently being viewed. e.g., INBOX, SPAM, WORK, PERSONAL, TRASH.")
    last_action_status: str = Field(description="Status or error message from the previous action.")


class Action(BaseModel):
    action_type: Literal["READ", "MOVE", "REPLY", "DELETE", "SWITCH_FOLDER", "DONE"] = Field(
        description="The type of action to perform."
    )
    email_id: Optional[str] = Field(default=None, description="The ID of the email to operate on (required for READ, MOVE, REPLY, DELETE).")
    folder_name: Optional[str] = Field(default=None, description="The target folder for MOVE or SWITCH_FOLDER (INBOX, SPAM, WORK, PERSONAL, TRASH).")
    reply_body: Optional[str] = Field(default=None, description="The content of the reply message (required for REPLY).")


class Reward(BaseModel):
    value: float = Field(description="Reward value for the step.")
    reason: str = Field(description="Reason for the reward.")


class State(BaseModel):
    emails: dict[str, Email] = Field(description="Dictionary of all emails by ID.")
    current_folder: str = Field(default="INBOX")
    reply_sent_to: dict[str, str] = Field(default_factory=dict, description="Records which email ID was replied to with what message.")
    step_count: int = 0
