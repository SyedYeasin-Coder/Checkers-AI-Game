import pygame
import os

WIDTH, HEIGHT = 800, 800
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH//COLS

# rgb
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
GREY = (128,128,128)

_current_dir = os.path.dirname(os.path.abspath(__file__))
_assets_path = os.path.join(_current_dir, '..', 'assets', 'crown.png')
CROWN = pygame.transform.scale(pygame.image.load(_assets_path), (44, 25))
