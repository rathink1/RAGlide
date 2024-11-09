from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class Location(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)

class ParaglidingSite(BaseModel):
    site_name: str
    location: Location
    elevation: float
    wind_direction: List[str]
    difficulty_level: str
    launch_type: str
    best_seasons: List[str]
    content: str
    author: Optional[str]
    date_added: str = Field(default_factory=lambda: datetime.now().isoformat())
    tags: List[str] = []

class QueryRequest(BaseModel):
    query: str
    location: Optional[Location] = None
    distance_km: Optional[float] = 50.0
    difficulty_level: Optional[str] = None
    wind_direction: Optional[str] = None
    n_results: int = 10

class SiteResponse(BaseModel):
    site_name: str
    location: Location
    elevation: float
    wind_direction: List[str]
    difficulty_level: str
    content: str
    relevance_score: float

class QueryResponse(BaseModel):
    answer: str
    sites: List[SiteResponse]