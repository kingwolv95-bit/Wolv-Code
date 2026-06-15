from pydantic import BaseModel
from typing import Any, List, Dict


class AgentResult(BaseModel):
    agent: str
    task: Any
    status: str
    confidence: float = 1.0
    summary: str = ""
    files_touched: List[str] = []
    validation: Dict[str, Any] = {}
    feedback: List[Any] = []
    next_action: str = ""
