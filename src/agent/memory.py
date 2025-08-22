from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class SessionState(BaseModel):
    dataset_path: Optional[str] = None
    filters: Dict[str, Any] = Field(default_factory=dict)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    history: List[Dict[str, str]] = Field(default_factory=list)

    def remember(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
