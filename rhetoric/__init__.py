"""rhetoric：小学语文修辞手法卡片与练习工具。

零第三方依赖，全部内容基于内置的八种修辞与例句库。
"""

__version__ = "0.1.0"

from .core import Question, QuizItem, make_questions, make_quiz, validate_count, validate_seed
from .data import (
    ALIASES,
    DATA,
    TYPES,
    Example,
    RhetoricType,
    get_definition,
    get_examples,
    get_keypoints,
    normalize_type,
)
from .render import render_cards, render_demo, render_sheet

__all__ = [
    "ALIASES",
    "DATA",
    "TYPES",
    "Example",
    "Question",
    "QuizItem",
    "RhetoricType",
    "__version__",
    "get_definition",
    "get_examples",
    "get_keypoints",
    "make_questions",
    "make_quiz",
    "normalize_type",
    "render_cards",
    "render_demo",
    "render_sheet",
    "validate_count",
    "validate_seed",
]
