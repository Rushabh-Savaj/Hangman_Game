from .engine import MASK_CHAR, HangmanState, HangmanEngine, _normalize_answer
from .data import WORDS, PHRASES
from .gui import run_gui
from .timing import run_cli, timed_input

# Define the public API of the package.
__all__ = [
    "MASK_CHAR", "HangmanState", "HangmanEngine", "_normalize_answer",
    "WORDS", "PHRASES", "run_gui", "run_cli", "timed_input",
]
