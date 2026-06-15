from pydantic import BaseModel
from typing import List, Any, Dict, Optional


class AgentResult(BaseModel):
    agent: str
    task: Optional[str]
    status: str
    confidence: float = 0.0
    summary: Optional[str] = None
    files_touched: List[str] = []
    validation: Dict[str, Any] = {}
    feedback: List[str] = []
    next_action: Optional[str] = None
