from dataclasses import dataclass
from typing import Optional, Any, List
from enum import Enum


class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"
    CANCELLED = "cancelled"


@dataclass
class OperationResult:
    status: Status
    data: Optional[Any] = None
    error: Optional[str] = None
    progress: float = 0.0
    message: str = ""

    @classmethod
    def success(cls, data: Any = None, message: str = ""):
        return cls(Status.SUCCESS, data=data, message=message, progress=100.0)

    @classmethod
    def error(cls, error: str):
        return cls(Status.ERROR, error=error)

    @classmethod
    def running(cls, progress: float = 0.0, message: str = ""):
        return cls(Status.RUNNING, progress=progress, message=message)


@dataclass
class NewsItem:
    title: str
    link: str
    pub_date: str
    thumbnail: str = ""
    description: str = ""
    content: str = ""
    processed_content: str = ""
    images: List[str] = None
    audio_path: str = ""
    video_path: str = ""

    def __post_init__(self):
        if self.images is None:
            self.images = []