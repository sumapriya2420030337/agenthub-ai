from enum import Enum


class ProviderStatus(str, Enum):

    AVAILABLE = "available"

    UNAVAILABLE = "unavailable"


class CapabilityType(str, Enum):

    OCR = "ocr"

    TRANSLATION = "translation"

    SUMMARIZATION = "summarization"

    CHAT = "chat"