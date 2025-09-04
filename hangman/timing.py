from typing import Optional
import threading
import queue as _queue_mod
import time as _time_mod


def timed_input(prompt: str, timeout: int) -> Optional[str]:
    """
    Ask the user for input, but only wait 'timeout' seconds.
    If time runs out, return None.
    """
    print(prompt, end="", flush=True)
    pipe: "_queue_mod.Queue[str]" = _queue_mod.Queue()

    def reader_task():
        try:
            line = input()
        except Exception:
            line = ""
        pipe.put(line)

    worker = threading.Thread(target=reader_task, daemon=True)
    worker.start()

    sec_left = timeout
    while sec_left > 0 and worker.is_alive():
        print(f"\rTime left: {sec_left:2d}s   ", end="", flush=True)
        _time_mod.sleep(1)
        sec_left -= 1

    if worker.is_alive():
        print("\n Time's up!")
        return None
    return pipe.get().strip()


def run_cli():
    """
    Run full Hangman game in the terminal.
    Uses timed_input() so each guess has a time limit.
    """
    print("Hangman")
    from .engine import HangmanEngine
    from .data import WORDS, PHRASES

    core = HangmanEngine(WORDS, PHRASES, lives=6)
    # Ask the player for difficulty mode
    mode = (
        input("Choose difficulty [basic/intermediate]: ")
        .strip()
        .lower()
        or "basic"
    )

    if mode not in {"basic", "intermediate"}:
        mode = "basic"
    core.start(mode)

    while True:
        snap = core.state
        print(
            f"\n{snap.masked}\n"
            f"Lives: {snap.lives} "
            f"Guessed: {' '.join(sorted(snap.guessed))}"
        )

        if snap.is_won:
            print("Correct! You guessed it.")
            break
        if snap.is_lost:
            print(f"Out of lives. Answer: {snap.answer}")
            break
        # Each guess must be entered within 15 seconds
        shot = timed_input("Enter a letter: ", 15)
        if shot is None:
            core.timeout()
            continue
        core.guess(shot)
