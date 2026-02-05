from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class FactCheckRequest(BaseModel):
    content: str = Field(...)
    num_sources: int = Field(default=20, ge=1, le=100)
    max_claims: int = Field(default=10, ge=1, le=50)
    max_sources: int = Field(default=5, ge=1, le=20)
    pipeline: Literal['gemini', 'minicheck'] = Field(default='gemini')

class ClaimResult(BaseModel):
    claim: str
    verdict: str
    summary: str
    key_sources: List[str]
    limitations: List[str]
    queries: Optional[List[str]] = None

class FactCheckResponse(BaseModel):
    claims: List[ClaimResult]
    total_claims: int
    pipeline: Literal['gemini', 'minicheck']