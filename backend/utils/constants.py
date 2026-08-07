API_PREFIX = "/api/v1"

DEFAULT_TRUST_SCORE = 75

DEFAULT_AVAILABLE = True

DEFAULT_TIMEOUT = 30

MAX_TRUST_SCORE = 100
"""
Application-wide constants.
"""

# ===========================
# API ROUTES
# ===========================

API_PREFIX = "/api"

BROKER_ROUTE = "/broker"
EXECUTE_ROUTE = "/execute"
HEALTH_ROUTE = "/health"

# ===========================
# REQUEST TIMEOUTS
# ===========================

DEFAULT_REQUEST_TIMEOUT = 30

# ===========================
# PROVIDER RANKING WEIGHTS
# ===========================

DEFAULT_RANKING_WEIGHTS = {
    "trust": 0.40,
    "price": 0.25,
    "latency": 0.20,
    "availability": 0.15,
}

# ===========================
# RESPONSE MESSAGES
# ===========================

SUCCESS_MESSAGE = "Request processed successfully"

BROKER_SUCCESS = "Provider recommendation generated successfully"

EXECUTION_SUCCESS = "Provider executed successfully"

REGISTRY_ERROR = "Failed to communicate with Capability Registry"

AI_ERROR = "AI service unavailable"

TIMEOUT_ERROR = "Request timed out"

VALIDATION_ERROR = "Validation failed"

# ===========================
# SUPPORTED LANGUAGES
# ===========================

SUPPORTED_LANGUAGES = [
    "English",
    "French",
    "German",
    "Spanish",
    "Hindi",
    "Telugu",
    "Tamil",
]

# ===========================
# SUPPORTED TASKS
# ===========================

SUPPORTED_TASKS = [
    "translation",
    "summarization",
    "ocr",
    "question_answering",
    "classification",
    "chat",
]
