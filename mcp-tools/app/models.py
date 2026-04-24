from pydantic import BaseModel, Field
from typing import Any, Dict, Optional


class ToolParameter(BaseModel):
    type: str
    description: Optional[str] = None
    default: Optional[Any] = None


class Tool(BaseModel):
    name: str = Field(..., description="Unique name of the tool")
    description: str = Field(..., description="What the tool does")
    parameters: Dict[str, ToolParameter] = Field(
        default_factory=dict, description="Parameters the tool accepts"
    )


class ToolExecutionRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)


class ToolExecutionResponse(BaseModel):
    success: bool
    result: Any = None
    error: Optional[str] = None
