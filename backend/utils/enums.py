from enum import Enum


class ProviderStatus(str, Enum):

    AVAILABLE = "available"

    UNAVAILABLE = "unavailable"


class CapabilityType(str, Enum):

    OCR = "ocr"

    TRANSLATION = "translation"

    SUMMARIZATION = "summarization"

    CHAT = "chat"
"""
Application enums used across the Backend AI module.
"""

from enum import Enum


class TaskType(str, Enum):
    TRANSLATION = "translation"
    SUMMARIZATION = "summarization"
    OCR = "ocr"
    QUESTION_ANSWERING = "question_answering"
    CLASSIFICATION = "classification"
    CHAT = "chat"
    UNKNOWN = "unknown"


class InputType(str, Enum):
    TEXT = "text"
    PDF = "pdf"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    URL = "url"
    UNKNOWN = "unknown"


class ProviderType(str, Enum):
    GROQ = "groq"
    GEMINI = "gemini"
    OPENAI = "openai"
    LOCAL = "local"


class PriorityType(str, Enum):
    QUALITY = "quality"
    SPEED = "speed"
    PRICE = "price"
    BALANCED = "balanced"


class ExecutionStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"


class ProviderStatus(str, Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    MAINTENANCE = "maintenance"
