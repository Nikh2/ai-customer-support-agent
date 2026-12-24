from pydantic import BaseModel, Field
from typing import Literal, Optional

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    sources: list[str] = []
    handoff: bool = False

class OrderLookupInput(BaseModel):
    order_id: str = Field(pattern=r"^ORD-[0-9]{4,8}$")

class EligibilityInput(BaseModel):
    order_id: str = Field(pattern=r"^ORD-[0-9]{4,8}$")
    request_type: Literal["return", "refund", "replacement"]

class TicketUpdateInput(BaseModel):
    ticket_id: str = Field(pattern=r"^TKT-[0-9]{4,8}$")
    status: Literal["open", "in_progress", "resolved"]
    note: str = Field(min_length=3, max_length=500)

class FeedbackInput(BaseModel):
    conversation_id: str
    rating: Literal[1, 2, 3, 4, 5]
    comment: str = Field(default="", max_length=500)
