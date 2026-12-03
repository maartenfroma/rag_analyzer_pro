from dataclasses import dataclass
from datetime import datetime   


@dataclass

class ChatData:
    id: int | None = None
    account_id: int | None = None
    question: str = ""
    answer: str = ""
    created_at: datetime | None = None