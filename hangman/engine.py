from __future__ import annotations
import string
import random as _random_mod
from dataclasses import dataclass, field
from typing import Iterable, Optional, Set

MASK_CHAR = "_"  # Character shown instead of hidden letters


def _normalize_answer(text_input: str) -> str:
    """
    Clean up the input text:
    - Convert to uppercase
    - Keep only A–Z letters and spaces
    - Strip leading/trailing spaces
    """
    src = (text_input or "").upper()
    allowed_chars = string.ascii_uppercase + " "
    return "".join(ch for ch in src if ch in allowed_chars).strip()


@dataclass
class HangmanState:
    answer: str
    lives: int
    guessed: Set[str] = field(default_factory=set)

    @property
    def masked(self) -> str:
        """
        Replace any unguessed letters in the word/phrase with "MASK_CHAR".
        """
        return " ".join(
            ch if (ch == " " or ch in self.guessed) else MASK_CHAR
            for ch in self.answer
        )

    @property
    def is_won(self) -> bool:
        """Check if all letters have been guessed."""
        return all(ch == " " or ch in self.guessed for ch in self.answer)

    @property
    def is_lost(self) -> bool:
        """Check if player has no lives left and hasn't already won."""
        return self.lives <= 0 and not self.is_won


class HangmanEngine:
    """
    Chooses a random word/phrase.
    Tracks guesses and lives.
    It modifies its state after every guess and timeout.
    """

    def __init__(
        self,
        words: Iterable[str],
        phrases: Iterable[str],
        lives: int = 6,
        rng: Optional[_random_mod.Random] = None,
    ):
        self._prng = rng or _random_mod.Random()
        self._lexicon = [w.strip() for w in words if w and w.strip()]
        self._idioms = [p.strip() for p in phrases if p and p.strip()]
        if not self._lexicon or not self._idioms:
            raise ValueError("words and phrases must not be empty")

        self._life_pool = lives
        self._game_state: Optional[HangmanState] = None

    def start(self, difficulty: str = "basic") -> HangmanState:
        """
        Start a new round of the game.
        """
        if difficulty not in {"basic", "intermediate"}:
            raise ValueError("difficulty must be 'basic' or 'intermediate'")

        chosen_raw = self._prng.choice(
            self._lexicon if difficulty == "basic" else self._idioms
        )

        # Normalize text before storing it in state
        self._game_state = HangmanState(
            answer=_normalize_answer(chosen_raw),
            lives=self._life_pool,
            guessed=set()
        )
        return self.state

    @property
    def state(self) -> HangmanState:
        """Return the current game state."""
        if self._game_state is None:
            raise RuntimeError("game not started")
        return self._game_state

    def guess(self, letter: str) -> HangmanState:
        if self._game_state is None:
            raise RuntimeError("game not started")

        token = (letter or "").strip().upper()
        if len(token) != 1 or token not in string.ascii_uppercase:
            return self._game_state
        if token in self._game_state.guessed:
            return self._game_state

        new_guessed = set(self._game_state.guessed)
        new_guessed.add(token)

        # Lose a life only if the guessed letter is not in the answer
        remaining_lives = self._game_state.lives - (
            0 if token in self._game_state.answer else 1
        )

        self._game_state = HangmanState(
            answer=self._game_state.answer,
            lives=remaining_lives,
            guessed=new_guessed
        )
        return self._game_state

    def timeout(self) -> HangmanState:
        """
        Player runs out of time → lose one life.
        """
        if self._game_state is None:
            raise RuntimeError("game not started")

        self._game_state = HangmanState(
            answer=self._game_state.answer,
            lives=self._game_state.lives - 1,
            guessed=set(self._game_state.guessed),
        )
        return self._game_state
