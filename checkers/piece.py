import pygame
from copy import copy as shallow_copy
from .constants import RED, WHITE, GREY, CROWN

class Piece:
    PADDING = 15
    OUTLINE = 2

    def __init__(self, row, col, color, square_size):
        self.row = row
        self.col = col
        self.color = color
        self.square_size = square_size
        self.king = False
        self.x = 0
        self.y = 0
        self.calc_pos()
        self._update_crown()

    def calc_pos(self):
        self.x = self.square_size * self.col + self.square_size // 2
        self.y = self.square_size * self.row + self.square_size // 2

    def _update_crown(self):
        crown_size = max(20, self.square_size // 2)
        self.crown = pygame.transform.scale(CROWN, (crown_size, crown_size))

    def make_king(self):
        self.king = True
        self._update_crown()
    
    def draw(self, win):
        radius = self.square_size // 2 - self.PADDING
        pygame.draw.circle(win, GREY, (self.x, self.y), radius + self.OUTLINE)
        pygame.draw.circle(win, self.color, (self.x, self.y), radius)
        if self.king:
            win.blit(self.crown, (self.x - self.crown.get_width() // 2, self.y - self.crown.get_height() // 2))

    def move(self, row, col):
        self.row = row
        self.col = col
        self.calc_pos()

    def __deepcopy__(self, memo):
        # Create a shallow copy to avoid pygame.Surface pickle error
        cls = self.__class__
        result = cls.__new__(cls)
        memo[id(self)] = result
        for k, v in self.__dict__.items():
            if k == 'crown':  # Don't deepcopy the pygame Surface, recreate it
                continue
            setattr(result, k, shallow_copy(v))
        result._update_crown()  # Recreate the crown surface
        return result

    def __repr__(self):
        return str(self.color)
