import string


def run_gui():
    """
    Launch the Hangman game in a Tkinter window.
    Manages the game state, timer and button presses.
    """
    try:
        import tkinter as tk
        from tkinter import messagebox as _mbox
    except Exception as gui_exc:
        print("GUI unavailable:", gui_exc)
        raise

    from .engine import HangmanEngine, HangmanState
    from .data import WORDS, PHRASES

    core = HangmanEngine(WORDS, PHRASES, lives=6)

    app = tk.Tk()
    app.title("Hangman - GUI")
    app.geometry("820x520")
    app.resizable(False, False)

    # Track current settings and display values
    level_mode = tk.StringVar(value="basic")
    ui_lives = tk.StringVar(value="-")
    ui_wrong = tk.StringVar(value="-")
    ui_time = tk.StringVar(value="15s")
    ui_masked = tk.StringVar(value="— — — — —")
    ui_status = tk.StringVar(value="Click 'Start / New Round' to begin.")

    # Timer bookkeeping
    tick_box = {"value": 15}        # countdown in seconds
    tick_handle = {"id": None}

    alpha_btns: dict[str, tk.Button] = {}  # buttons for A–Z letters

    def count_misses(st: HangmanState) -> int:
        """Count how many wrong letters were guessed."""
        return sum(1 for g in st.guessed if g not in st.answer)

    def set_alpha_state(state: str):
        """Enable or disable all letter buttons."""
        for b in alpha_btns.values():
            b.config(state=state)

    def reset_alpha():
        """Reset all letter buttons to active."""
        for _ch, btn in alpha_btns.items():
            btn.config(state="normal")

    def halt_timer():
        """Stop the countdown timer if running."""
        if tick_handle["id"] is not None:
            try:
                app.after_cancel(tick_handle["id"])
            except Exception:
                pass
            tick_handle["id"] = None

    def on_tick():
        """Update countdown each second and handle timeout."""
        sec_now = tick_box["value"] - 1
        tick_box["value"] = sec_now
        ui_time.set(f"{sec_now}s")
        if sec_now <= 0:
            core.timeout()
            refresh_view()
            if not core.state.is_won and not core.state.is_lost:
                reset_timer()  # start a new countdown
            else:
                halt_timer()
        else:
            tick_handle["id"] = app.after(1000, on_tick)

    def reset_timer():
        """Reset countdown timer back to 15 seconds."""
        halt_timer()
        tick_box["value"] = 15
        ui_time.set("15s")
        tick_handle["id"] = app.after(1000, on_tick)

    def begin_round():
        """Start a new game round."""
        core.start(level_mode.get())
        reset_alpha()
        field_entry.delete(0, tk.END)
        reset_timer()
        refresh_view(initial=True)

    def end_round(msg: str, title: str):
        """Show message box when game ends."""
        halt_timer()
        set_alpha_state("disabled")
        _mbox.showinfo(title, msg)

    def refresh_view(initial: bool = False):
        """Refresh UI labels and check game status."""
        snap = core.state
        ui_masked.set(snap.masked)
        ui_lives.set(str(snap.lives))
        ui_wrong.set(str(count_misses(snap)))

        # Disable already guessed letters
        for ch in string.ascii_uppercase:
            if ch in snap.guessed:
                alpha_btns[ch].config(state="disabled")

        if snap.is_won:
            ui_status.set("You won!")
            end_round("Great job! You guessed the word/phrase.", "You won!")
        elif snap.is_lost:
            ui_status.set(f"Out of lives. Answer: {snap.answer}")
            end_round(f"You ran out of lives.\nAnswer: {snap.answer}",
                      "Game over")
        else:
            if initial:
                ui_status.set("Round started. Enter a letter.")

    def make_guess(letter: str):
        """Process a guessed letter and refresh UI."""
        core.guess(letter)
        refresh_view()
        if not core.state.is_won and not core.state.is_lost:
            reset_timer()

    def handle_guess_click(ch: str):
        """Handle guess via letter button click."""
        btn = alpha_btns.get(ch)
        if btn and btn["state"] == "normal":
            btn.config(state="disabled")
            make_guess(ch)

    def submit_from_field(_evt=None):
        """Handle guess via text field entry."""
        try:
            _ = core.state
        except RuntimeError:
            ui_status.set("Click 'Start / New Round' to begin.")
            field_entry.delete(0, tk.END)
            return

        raw_val = field_entry.get().strip()
        field_entry.delete(0, tk.END)

        token = raw_val[:1].upper() if raw_val else ""
        if len(token) != 1 or token not in string.ascii_uppercase:
            ui_status.set("Enter a single letter A–Z.")
            return

        btn = alpha_btns.get(token)
        if btn is None or btn["state"] != "normal":
            ui_status.set("That letter is already used.")
            return

        btn.config(state="disabled")
        make_guess(token)

    # --- Tkinter layout setup ---
    hdr = tk.Frame(app, pady=8)
    hdr.pack(fill=tk.X)
    tk.Label(hdr, text="Hangman", font=("Segoe UI", 24, "bold")).pack()

    ctl = tk.Frame(app, pady=6)
    ctl.pack(fill=tk.X)
    tk.Label(
        ctl,
        text="Choose level:",
        font=("Segoe UI", 11)
    ).pack(side=tk.LEFT, padx=(12, 6))

    tk.Radiobutton(
        ctl,
        text="Basic (Word)",
        value="basic",
        variable=level_mode
    ).pack(side=tk.LEFT)

    tk.Radiobutton(
        ctl,
        text="Intermediate (Phrase)",
        value="intermediate",
        variable=level_mode
    ).pack(side=tk.LEFT, padx=(8, 0))

    tk.Button(
        ctl,
        text="Start / New Round",
        command=begin_round
    ).pack(side=tk.LEFT, padx=12)

    tk.Button(ctl, text="Quit", command=app.destroy).pack(side=tk.LEFT)

    # Status row for lives, wrong guesses, and timer
    stat_row = tk.Frame(app, pady=4)
    stat_row.pack(fill=tk.X)
    tk.Label(
        stat_row,
        text="Lives:",
        font=("Segoe UI", 11, "bold")
    ).pack(side=tk.LEFT, padx=(12, 4))

    tk.Label(
        stat_row,
        textvariable=ui_lives,
        font=("Segoe UI", 11)
    ).pack(side=tk.LEFT)

    tk.Label(
        stat_row,
        text="Wrong:",
        font=("Segoe UI", 11, "bold")
    ).pack(side=tk.LEFT)

    tk.Label(
        stat_row,
        textvariable=ui_wrong,
        font=("Segoe UI", 11)
    ).pack(side=tk.LEFT)

    tk.Label(
        stat_row,
        text="Time:",
        font=("Segoe UI", 11, "bold")
    ).pack(side=tk.LEFT)

    tk.Label(
        stat_row,
        textvariable=ui_time,
        font=("Segoe UI", 11)
    ).pack(side=tk.LEFT)

    # Word/phrase display
    mask_frame = tk.Frame(app, pady=12)
    mask_frame.pack()
    tk.Label(mask_frame, textvariable=ui_masked, font=("Consolas", 28)).pack()

    # Guess entry field
    guess_row = tk.Frame(app, pady=8)
    guess_row.pack()
    tk.Label(
        guess_row,
        text="Enter a letter:",
        font=("Segoe UI", 11)
    ).pack(side=tk.LEFT, padx=(0, 6))
    field_entry = tk.Entry(guess_row, width=5, font=("Segoe UI", 14))
    field_entry.pack(side=tk.LEFT)
    field_entry.bind("<Return>", submit_from_field)
    tk.Button(
        guess_row,
        text="Guess",
        command=submit_from_field
    ).pack(side=tk.LEFT, padx=8)

    # Letter buttons A–Z
    letters_box = tk.LabelFrame(app, text="Letters", padx=8, pady=8)
    letters_box.pack(padx=12, pady=6, fill=tk.X)
    cols = 13
    for i, ch in enumerate(string.ascii_uppercase):
        r, c = divmod(i, cols)
        btn = tk.Button(
            letters_box,
            text=ch,
            width=3,
            command=lambda x=ch: handle_guess_click(x))
        btn.grid(row=r, column=c, padx=3, pady=4)
        alpha_btns[ch] = btn

    footer = tk.Frame(app, pady=10)
    footer.pack(fill=tk.X)
    tk.Label(
        footer,
        textvariable=ui_status,
        font=("Segoe UI", 10, "italic")
    ).pack()

    set_alpha_state("disabled")  # disable letters until round starts
    app.mainloop()
