import pygame
from .constants import RED, WHITE, BLUE
from checkers.board import Board

class Game:
    def __init__(self, win, board, ui_height=120, board_offset_x=0):
        self.win = win
        self.board = board
        self.ui_height = ui_height
        self.board_offset_x = board_offset_x
        self.board_offset_y = ui_height
        self.selected = None
        self.turn = RED
        self.valid_moves = {}
        self.last_captured_color = None  # Track which player's piece was captured
    
    def update_window(self, win, board_offset_x):
        """Update window reference and board offset when window is resized."""
        self.win = win
        self.board_offset_x = board_offset_x
    
    def update(self):
        board_surface = pygame.Surface((self.board.cols * self.board.square_size, self.board.rows * self.board.square_size))
        self.board.draw(board_surface)
        self.draw_valid_moves(self.valid_moves, board_surface)
        self.win.blit(board_surface, (self.board_offset_x, self.board_offset_y))

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}

    def winner(self):
        # Check if a player has no pieces left
        board_winner = self.board.winner()
        if board_winner:
            return board_winner
        
        # Check for deadlock: if current player has no valid moves
        if not self.board.has_valid_moves(self.turn):
            # Compare piece counts to determine winner
            if self.board.white_left > self.board.red_left:
                return WHITE  # AI has more pieces
            elif self.board.red_left > self.board.white_left:
                return RED    # Human has more pieces
            else:
                return "DRAW"  # Equal pieces = draw
        
        return None

    def reset(self):
        self._init()

    def select(self, row, col):
        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)
        
        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True
            
        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                # Track which color was captured
                self.last_captured_color = skipped[0].color if skipped else None
                self.board.remove(skipped)
            else:
                self.last_captured_color = None
            self.change_turn()
        else:
            return False

        return True

    def draw_valid_moves(self, moves, surface):
        for move in moves:
            row, col = move
            pygame.draw.circle(surface, BLUE, (col * self.board.square_size + self.board.square_size // 2, row * self.board.square_size + self.board.square_size // 2), 15)

    def change_turn(self):
        self.valid_moves = {}
        if self.turn == RED:
            self.turn = WHITE
        else:
            self.turn = RED

    def get_board(self):
        return self.board

    def ai_move(self, board):
        self.board = board
        self.change_turn()
    
    def get_human_score(self):
        """Get the human player (RED) score based on pieces captured"""
        return 12 - self.board.red_left
    
    def get_ai_score(self):
        """Get the AI player (WHITE) score based on pieces captured"""
        return 12 - self.board.white_left