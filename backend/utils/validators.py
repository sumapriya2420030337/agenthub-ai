from utils.constants import SUPPORTED_LANGUAGES, SUPPORTED_TASKS


def is_valid_language(language: str) -> bool:
    return language.strip().title() in SUPPORTED_LANGUAGES


def is_valid_task(task: str) -> bool:
    return task.strip().lower() in SUPPORTED_TASKS


def is_valid_budget(budget: float | int | None) -> bool:
    if budget is None:
        return True
    return budget >= 0


def is_valid_timeout(timeout: int) -> bool:
    return timeout > 0