"""Application entry point: an interactive terminal chess game.

Run with ``uv run python -m chesslab.main``. You enter moves for both sides,
so you can experiment with the environment directly. Moves may be given in UCI
(``e2e4``) or SAN (``Nf3``). Type ``help`` for commands.
"""

import sys

from chesslab.env import ChessEnv


def _supports_unicode() -> bool:
    """Return ``True`` if stdout can encode unicode chess glyphs."""
    encoding = sys.stdout.encoding or "ascii"
    try:
        "\u2654\u265f".encode(encoding)
    except (UnicodeEncodeError, LookupError):
        return False
    return True


def _print_help() -> None:
    print(
        "\nCommands:\n"
        "  <move>   Play a move in UCI (e2e4) or SAN (Nf3) notation\n"
        "  moves    List the legal moves in this position\n"
        "  fen      Show the current position as FEN\n"
        "  help     Show this help\n"
        "  quit     Exit the game\n"
    )


def main() -> None:
    """Run an interactive human-vs-human game against the environment."""
    env = ChessEnv()
    board = env.reset()

    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    use_unicode = _supports_unicode()

    print("Algorithmic Chess Lab -- interactive environment")
    _print_help()
    print(env.render(unicode=use_unicode))

    while not (board.is_game_over()):
        side = "White" if board.turn else "Black"
        try:
            raw = input(f"\n{side} to move> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return

        if not raw:
            continue
        if raw in {"quit", "exit"}:
            print("Goodbye.")
            return
        if raw == "help":
            _print_help()
            continue
        if raw == "fen":
            print(board.fen())
            continue
        if raw == "moves":
            print(" ".join(board.san(m) for m in env.legal_actions()))
            continue

        try:
            result = env.step(raw)
        except ValueError as error:
            print(f"  {error}")
            continue

        print(env.render(unicode=use_unicode))
        if result.terminated:
            print(f"\nGame over: {board.result()} ({board.outcome().termination.name})")


if __name__ == "__main__":
    main()
