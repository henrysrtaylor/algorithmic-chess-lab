"""Pygame front end: a window to play chess in, or to watch agents play.

Each side is either an agent (a Player) or None. None means a human plays that
side with the mouse: click one of your pieces, then the square to move it to.

The window never applies chess rules itself. Every move, human or agent, goes
through env.step(), exactly as in a headless game.
"""

import chess
import pygame

from chesslab.agents import Player
from chesslab.env import ChessEnv
from chesslab.env.game import describe_result

# Sizes in pixels, and timing.
SQUARE = 80  # one board square
BOARD = SQUARE * 8  # the whole board
STATUS_HEIGHT = 40  # the text bar under the board
AGENT_DELAY_MS = 500  # pause before each agent move, so you can follow the game

# Colours as (red, green, blue).
LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
LAST_MOVE = (205, 210, 106)
SELECTED = (246, 246, 105)
CHECK = (235, 97, 80)
STATUS_BG = (40, 40, 40)
STATUS_TEXT = (230, 230, 230)

# The outline chess symbols from the font (see make_piece_image for how
# they're turned into white and black pieces).
SYMBOLS = {
    chess.KING: "♔",
    chess.QUEEN: "♕",
    chess.ROOK: "♖",
    chess.BISHOP: "♗",
    chess.KNIGHT: "♘",
    chess.PAWN: "♙",
}
PROMOTION_PIECES = [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT]


class ChessWindow:
    """A window that plays one game. Create it, then call run()."""

    def __init__(
        self, white: Player | None, black: Player | None, env: ChessEnv
    ) -> None:
        self.players = {chess.WHITE: white, chess.BLACK: black}
        self.env = env
        self.board = env.reset()

        # What the window keeps track of between frames.
        self.finished = False  # True once the game ends or hits max_plies
        self.selected: chess.Square | None = None  # the piece the human picked
        self.promotion_moves: list[chess.Move] = []  # not empty = picker is open
        self.last_move_time = 0  # in milliseconds, for the agent delay

        # Open the window, and draw each kind of piece once to reuse later.
        pygame.init()
        self.screen = pygame.display.set_mode((BOARD, BOARD + STATUS_HEIGHT))
        pygame.display.set_caption("Algorithmic Chess Lab")
        self.font = pygame.font.SysFont("segoeui,arial", 20)
        piece_font = pygame.font.SysFont("segoeuisymbol,dejavusans", 64)
        self.piece_images = {
            (piece_type, colour): make_piece_image(piece_font, piece_type, colour)
            for piece_type in SYMBOLS
            for colour in chess.COLORS
        }

    def run(self) -> chess.Board:
        """Show the window until it is closed, then return the final board."""
        clock = pygame.time.Clock()
        running = True
        # A pygame program is one loop, repeated every frame:
        # handle input -> update the game -> draw -> show the drawing.
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:  # the window's close button
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.on_click(event.pos)  # button 1 = left mouse button

            self.play_agent_move()
            self.draw()
            pygame.display.flip()  # show everything drawn this frame
            clock.tick(30)  # wait, so the loop runs at most 30 times a second

        pygame.quit()
        return self.board

    # --- Playing moves ---------------------------------------------------------

    def play(self, move: chess.Move) -> None:
        """Send a move to the backend and clear the human's selection."""
        result = self.env.step(move)
        self.finished = result.terminated or result.truncated
        self.selected = None
        self.promotion_moves = []
        self.last_move_time = pygame.time.get_ticks()

    def play_agent_move(self) -> None:
        """If it's an agent's turn and the delay has passed, let it move."""
        agent = self.players[self.board.turn]
        waited = pygame.time.get_ticks() - self.last_move_time
        if agent is None or self.finished or waited < AGENT_DELAY_MS:
            return
        # Give the agent a copy, so it can't change the real game while searching.
        self.play(agent.choose_move(self.board.copy()))

    def on_click(self, pos: tuple[int, int]) -> None:
        """Handle a left click. Clicks only count on a human's turn."""
        if self.finished or self.players[self.board.turn] is not None:
            return

        # 1. The promotion picker is open: play the chosen piece, or cancel.
        if self.promotion_moves:
            for i, move in enumerate(self.promotion_moves):
                if promotion_box(i).collidepoint(pos):
                    self.play(move)
                    return
            self.promotion_moves = []
            self.selected = None
            return

        square = square_at(pos)
        if square is None:  # clicked the status bar
            return

        # 2. The clicked square is a legal move for the selected piece.
        #    (If nothing is selected, no move matches and the list is empty.)
        moves = [
            m
            for m in self.board.legal_moves
            if m.from_square == self.selected and m.to_square == square
        ]
        if len(moves) == 1:
            self.play(moves[0])
            return
        if len(moves) > 1:
            # Only a pawn promotion gives several moves to one square (one per
            # piece), so open the picker, in the same order as PROMOTION_PIECES.
            self.promotion_moves = [
                chess.Move(moves[0].from_square, square, promotion=piece_type)
                for piece_type in PROMOTION_PIECES
            ]
            return

        # 3. Otherwise select the clicked piece if it's yours. Clicking the
        #    selected piece again, or anything else, clears the selection.
        piece = self.board.piece_at(square)
        if piece and piece.color == self.board.turn and square != self.selected:
            self.selected = square
        else:
            self.selected = None

    # --- Drawing -----------------------------------------------------------------
    # Things are drawn back to front: squares, highlights, pieces, picker.

    def draw(self) -> None:
        for square in chess.SQUARES:
            # a1 is dark and the colours alternate, so dark = file + rank is even.
            is_dark = (chess.square_file(square) + chess.square_rank(square)) % 2 == 0
            self.highlight(square, DARK if is_dark else LIGHT)

        if self.board.move_stack:
            last = self.board.peek()  # the most recent move
            self.highlight(last.from_square, LAST_MOVE)
            self.highlight(last.to_square, LAST_MOVE)
        if self.board.is_check():
            self.highlight(self.board.king(self.board.turn), CHECK)
        self.highlight(self.selected, SELECTED)

        for square, piece in self.board.piece_map().items():
            self.draw_piece(piece, square_rect(square))

        if self.promotion_moves:
            self.draw_promotion_picker()
        self.draw_status()

    def highlight(
        self, square: chess.Square | None, colour: tuple[int, int, int]
    ) -> None:
        """Fill a square with a colour. Does nothing if square is None."""
        if square is not None:
            pygame.draw.rect(self.screen, colour, square_rect(square))

    def draw_piece(self, piece: chess.Piece, rect: pygame.Rect) -> None:
        image = self.piece_images[piece.piece_type, piece.color]
        self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_promotion_picker(self) -> None:
        # Darken the board so the picker stands out. SRCALPHA lets the surface
        # be see-through; 140 out of 255 is how opaque the black is.
        shade = pygame.Surface((BOARD, BOARD), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 140))
        self.screen.blit(shade, (0, 0))

        for i, piece_type in enumerate(PROMOTION_PIECES):
            box = promotion_box(i)
            pygame.draw.rect(self.screen, LIGHT, box)
            pygame.draw.rect(self.screen, DARK, box, width=3)  # the border
            self.draw_piece(chess.Piece(piece_type, self.board.turn), box)

    def draw_status(self) -> None:
        if self.finished:
            text = f"Game over: {describe_result(self.board)}"
        else:
            side = "White" if self.board.turn == chess.WHITE else "Black"
            agent = self.players[self.board.turn]
            who = "you" if agent is None else f"{agent.name} is thinking"
            text = f"{side} to move ({who})"

        bar = pygame.Rect(0, BOARD, BOARD, STATUS_HEIGHT)
        pygame.draw.rect(self.screen, STATUS_BG, bar)
        rendered = self.font.render(text, True, STATUS_TEXT)
        self.screen.blit(rendered, rendered.get_rect(center=bar.center))


# --- Board geometry ------------------------------------------------------------
# White is at the bottom, so rank 8 is the top row of the screen and file a is
# the left column. Pixel y counts downwards from the top of the window.


def square_rect(square: chess.Square) -> pygame.Rect:
    """The pixel rectangle covering a square."""
    column = chess.square_file(square)  # 0 = a-file ... 7 = h-file
    row = 7 - chess.square_rank(square)  # 0 = top row (rank 8)
    return pygame.Rect(column * SQUARE, row * SQUARE, SQUARE, SQUARE)


def square_at(pos: tuple[int, int]) -> chess.Square | None:
    """The square under a pixel position, or None if it's below the board."""
    x, y = pos
    if x >= BOARD or y >= BOARD:
        return None
    return chess.square(x // SQUARE, 7 - y // SQUARE)


def promotion_box(i: int) -> pygame.Rect:
    """Box number i (0-3) of the promotion picker, centred on the board."""
    left = (BOARD - len(PROMOTION_PIECES) * SQUARE) // 2
    top = (BOARD - SQUARE) // 2
    return pygame.Rect(left + i * SQUARE, top, SQUARE, SQUARE)


def make_piece_image(
    font: pygame.font.Font, piece_type: chess.PieceType, colour: chess.Color
) -> pygame.Surface:
    """Draw one piece: its shape filled in the piece's colour, lines on top.

    The font's chess symbols are only outlines, hollow inside, so colouring the
    symbol alone would make white and black pieces look almost the same.
    """
    if colour == chess.WHITE:
        body_colour, line_colour = (255, 255, 255), (0, 0, 0)
    else:
        body_colour, line_colour = (30, 30, 30), (225, 225, 225)

    lines = font.render(SYMBOLS[piece_type], True, line_colour)

    # Work out the piece's filled shape with a mask (a grid of on/off pixels).
    # The top-left corner of the image is always outside the piece.
    mask = pygame.mask.from_surface(lines)  # on = the symbol's lines
    mask.invert()  # on = everything else: around the piece AND inside it
    mask = mask.connected_component((0, 0))  # on = only the part around it
    mask.invert()  # on = the piece's whole shape, holes filled in

    # Paint the shape in the body colour (transparent elsewhere), then the lines.
    image = mask.to_surface(setcolor=body_colour, unsetcolor=(0, 0, 0, 0))
    image.blit(lines, (0, 0))
    return image
