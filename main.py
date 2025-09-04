from hangman import run_gui, run_cli

if __name__ == "__main__":
    try:
        run_gui()
    except Exception as exc:
        print(
            "GUI not available or failed. Falling back to CLI.\nReason:",
            exc
        )
        run_cli()
