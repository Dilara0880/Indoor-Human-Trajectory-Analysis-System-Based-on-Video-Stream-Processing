from pydantic import BaseModel
from typing import List


class TrajectoryPoint(BaseModel):
    x: float
    y: float
    t: float


class Track(BaseModel):
    track_id: int
    trajectory: List[TrajectoryPoint]


class Event(BaseModel):
    track_id: int
    type: str
    duration: float | None = None


class AnalysisData(BaseModel):
    tracks: List[Track]
    events: List[Event]
    heatmap: List[List[float]]