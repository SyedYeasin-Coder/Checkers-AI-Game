import sys
import pygame
from checkers.constants import WIDTH, ROWS, COLS, RED, WHITE, BLACK
from checkers.board import Board
from checkers.game import Game
from minimax.algorithm import minimax
from sounds.sound_manager import SoundManager

FPS = 60
UI_PANEL_HEIGHT = 120
BOARD_ROWS = ROWS
BOARD_COLS = COLS

DEFAULT_SQUARE_SIZE = WIDTH // COLS
SETTINGS = {
    'square_size': DEFAULT_SQUARE_SIZE,
    'window_width': 1200,
    'window_height': WIDTH + UI_PANEL_HEIGHT,
    'volume': 0.5,
    'window_width_index': 0,
    'board_size_index': 2
}
WINDOW_WIDTH_PRESETS = [800, 900, 1000]
BOARD_SIZE_OPTIONS = [70, 80, 90, 100, 110, 120]

pygame.init()
try:
    pygame.mixer.init()
    pygame.mixer.music.set_volume(SETTINGS['volume'])
except pygame.error:
    pass

SOUND_MANAGER = SoundManager(volume=SETTINGS['volume'])

WIN = pygame.display.set_mode((SETTINGS['window_width'], SETTINGS['window_height']))
pygame.display.set_caption('Checkers AI')

TITLE_FONT = pygame.font.Font(None, 72)
LABEL_FONT = pygame.font.Font(None, 36)
SMALL_FONT = pygame.font.Font(None, 24)
DEBUG_FONT = pygame.font.Font(None, 28)

AI_DEBUG_ENABLED = False
AI_DEBUG_PAUSED = False
AI_DEBUG_STEP_DELAY_MS = 100
AI_DEBUG_SPEED_STEP_MS = 25
AI_DEBUG_MIN_DELAY_MS = 0
AI_DEBUG_MAX_DELAY_MS = 1000


def create_window(settings):
    settings['window_width'] = max(settings['window_width'], settings['square_size'] * BOARD_COLS + 40)
    settings['window_height'] = settings['square_size'] * BOARD_ROWS + UI_PANEL_HEIGHT
    return pygame.display.set_mode((settings['window_width'], settings['window_height']))


def get_row_col_from_mouse(pos, board_offset_x, board_offset_y, square_size):
    x, y = pos
    x -= board_offset_x
    y -= board_offset_y
    if x < 0 or y < 0:
        return None, None
    row = y // square_size
    col = x // square_size
    if row < 0 or col < 0 or row >= BOARD_ROWS or col >= BOARD_COLS:
        return None, None
    return row, col


def draw_button(win, rect, text, active=False, border_color=WHITE):
    color = (80, 80, 80) if not active else (110, 110, 110)
    pygame.draw.rect(win, color, rect, border_radius=10)
    pygame.draw.rect(win, border_color, rect, 2, border_radius=10)
    label = SMALL_FONT.render(text, True, WHITE)
    win.blit(label, label.get_rect(center=rect.center))


def draw_top_panel(win, game, settings):
    panel_color = (22, 22, 22)
    pygame.draw.rect(win, panel_color, (0, 0, settings['window_width'], UI_PANEL_HEIGHT))
    pygame.draw.line(win, (90, 90, 90), (0, UI_PANEL_HEIGHT - 1), (settings['window_width'], UI_PANEL_HEIGHT - 1), 2)

    score_box_width = 240
    score_box_height = 90
    padding = 16

    human_box = pygame.Rect(padding, 14, score_box_width, score_box_height)
    ai_box = pygame.Rect(settings['window_width'] - score_box_width - padding, 14, score_box_width, score_box_height)

    pygame.draw.rect(win, (35, 10, 10), human_box, border_radius=16)
    pygame.draw.rect(win, RED, human_box, 2, border_radius=16)
    pygame.draw.rect(win, (30, 30, 30), ai_box, border_radius=16)
    pygame.draw.rect(win, WHITE, ai_box, 2, border_radius=16)

    human_label = SMALL_FONT.render('HUMAN (RED)', True, (255, 140, 140))
    human_score = LABEL_FONT.render(str(game.get_human_score()), True, RED)
    human_pieces = SMALL_FONT.render(f'Pieces: {game.board.red_left}/12', True, (220, 180, 180))

    ai_label = SMALL_FONT.render('AI (WHITE)', True, (220, 220, 220))
    ai_score = LABEL_FONT.render(str(game.get_ai_score()), True, WHITE)
    ai_pieces = SMALL_FONT.render(f'Pieces: {game.board.white_left}/12', True, (200, 200, 200))

    win.blit(human_label, (human_box.x + 14, human_box.y + 10))
    win.blit(human_score, (human_box.x + 14, human_box.y + 34))
    win.blit(human_pieces, (human_box.x + 14, human_box.y + 62))

    win.blit(ai_label, (ai_box.x + 14, ai_box.y + 10))
    win.blit(ai_score, (ai_box.x + 14, ai_box.y + 34))
    win.blit(ai_pieces, (ai_box.x + 14, ai_box.y + 62))

    turn_text = SMALL_FONT.render('TURN: WHITE' if game.turn == WHITE else 'TURN: RED', True, WHITE)
    win.blit(turn_text, (settings['window_width'] // 2 - turn_text.get_width() // 2, 24))


def draw_game_over(win, winner, settings, sound_manager=None, play_sound=True):
    width = settings['window_width']
    height = settings['window_height']
    font_large = pygame.font.Font(None, 72)
    font_small = pygame.font.Font(None, 36)

    if winner == "DRAW":
        winner_text = 'IT\'S A DRAW!'
        winner_color = (200, 200, 200)  # Gray for draw
    else:
        winner_text = 'WHITE (AI) WINS!' if winner == WHITE else 'RED (HUMAN) WINS!'
        winner_color = WHITE if winner == WHITE else RED

    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    win.blit(overlay, (0, 0))

    text = font_large.render(winner_text, True, winner_color)
    text_rect = text.get_rect(center=(width // 2, height // 2 - 30))
    win.blit(text, text_rect)
    
    # Play win/loss sound once
    if play_sound and sound_manager:
        if winner == "DRAW":
            sound_manager.play('ai_win')  # AI wins - defeat sound
            pass
        elif winner == WHITE:
            sound_manager.play('ai_win')  # AI wins - defeat sound
        else:
            sound_manager.play('human_win')  # Human wins - victorious sound

    info_text = font_small.render('Press ENTER to return to menu', True, WHITE)
    info_rect = info_text.get_rect(center=(width // 2, height // 2 + 40))
    win.blit(info_text, info_rect)


def draw_tree_panel(win, tree, x, y, width, height):
    if not tree:
        return

    max_depth = 4
    max_children = 3
    node_radius = 18
    level_height = 110
    top = y + 45
    left = x + 20
    right = x + width - 20

    def collect_positions(node, depth, x_min, x_max):
        y_pos = top + depth * level_height
        children = node.get('children', [])[:max_children] if depth < max_depth else []
        positions = []
        child_positions = []
        for i, child in enumerate(children):
            span = (x_max - x_min) / max(len(children), 1)
            child_positions += collect_positions(child, depth + 1,
                                                 x_min + i * span,
                                                 x_min + (i + 1) * span)
        if children:
            direct_children = [p for p in child_positions if p['depth'] == depth + 1 and p['node'] in children]
            x_pos = sum(p['x'] for p in direct_children) / len(direct_children)
        else:
            x_pos = (x_min + x_max) / 2
        node_pos = {'node': node, 'depth': depth, 'x': x_pos, 'y': y_pos}
        return [node_pos] + child_positions

    positions = collect_positions(tree, 0, left, right)
    pos_map = {id(p['node']): p for p in positions}

    def draw_dashed_line(c1, c2, color):
        x1, y1 = c1
        x2, y2 = c2
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        dash_count = int(length // 10)
        for i in range(dash_count):
            start = i / dash_count
            end = (i + 0.5) / dash_count
            sx = x1 + (x2 - x1) * start
            sy = y1 + (y2 - y1) * start
            ex = x1 + (x2 - x1) * end
            ey = y1 + (y2 - y1) * end
            pygame.draw.line(win, color, (sx, sy), (ex, ey), 2)

    # Draw edges
    for item in positions:
        node = item['node']
        for child in node.get('children', [])[:max_children]:
            child_pos = pos_map.get(id(child))
            if child_pos:
                color = (255, 100, 100) if child.get('pruned') else WHITE
                if child.get('pruned'):
                    draw_dashed_line((item['x'], item['y']), (child_pos['x'], child_pos['y']), color)
                else:
                    pygame.draw.line(win, color, (item['x'], item['y']), (child_pos['x'], child_pos['y']), 2)

    # Draw nodes with detailed info
    for item in positions:
        node = item['node']
        cx, cy = int(item['x']), int(item['y'])
        fill = (80, 120, 220) if node.get('player') == 'MAX' else (220, 80, 80)
        border = WHITE if not node.get('pruned') else (180, 180, 180)
        pygame.draw.circle(win, fill, (cx, cy), node_radius)
        pygame.draw.circle(win, border, (cx, cy), node_radius, 2)

        # Display node value
        if node.get('pruned'):
            label = 'X'
        else:
            eval_val = node.get('eval')
            if eval_val is not None:
                label = f"{int(eval_val)}"
            else:
                label = '?'
        label_surface = pygame.font.Font(None, 14).render(label, True, WHITE)
        label_rect = label_surface.get_rect(center=(cx, cy))
        win.blit(label_surface, label_rect)
        
        
        alpha_val = node.get('alpha')
        beta_val = node.get('beta')
        if alpha_val is not None and beta_val is not None:
            alpha_str = 'inf' if alpha_val == float('-inf') else f"{int(alpha_val)}"
            beta_str = 'inf' if beta_val == float('inf') else f"{int(beta_val)}"
            ab_text = f"α:{alpha_str} β:{beta_str}"
            ab_surface = pygame.font.Font(None, 13).render(ab_text, True, (255, 255, 100))
            win.blit(ab_surface, (cx - ab_surface.get_width() // 2, cy + node_radius + 8))

    summary = DEBUG_FONT.render('Alpha-Beta Tree (Value | α:alpha β:beta) | Blue=MAX, Red=MIN', True, WHITE)
    win.blit(summary, (x + 16, y + 6))


def draw_ai_debug_overlay(win, info, settings, paused=False):
    if not info:
        return

    overlay_width = 1100
    overlay_height = 760
    x = 20
    y = UI_PANEL_HEIGHT + 20
    overlay = pygame.Surface((overlay_width, overlay_height), pygame.SRCALPHA)
    overlay.fill((24, 24, 24, 240))
    win.blit(overlay, (x, y))
    pygame.draw.rect(win, WHITE, (x, y, overlay_width, overlay_height), 3, border_radius=14)

    title = LABEL_FONT.render('AI DEBUG VIEW', True, WHITE)
    win.blit(title, (x + 18, y + 14))

    # Draw board snapshot
    position = info.get('position')
    board_snapshot_height = 360
    if position:
        board_surface = pygame.Surface((position.cols * position.square_size, position.rows * position.square_size))
        position.draw(board_surface)
        scaled_size = min(board_snapshot_height, overlay_width // 2 - 40)
        board_snapshot = pygame.transform.smoothscale(board_surface, (scaled_size, scaled_size))

        move_info = info.get('current_move')
        if move_info:
            cell = scaled_size / position.cols
            from_row, from_col = move_info['from']
            to_row, to_col = move_info['to']
            from_center = (int(from_col * cell + cell / 2), int(from_row * cell + cell / 2))
            to_center = (int(to_col * cell + cell / 2), int(to_row * cell + cell / 2))
            pygame.draw.circle(board_snapshot, (255, 255, 0), from_center, 12, 3)
            pygame.draw.circle(board_snapshot, (0, 255, 0), to_center, 12, 3)
            pygame.draw.line(board_snapshot, (255, 255, 0), from_center, to_center, 2)

        win.blit(board_snapshot, (x + 28, y + 54))

    tree_panel_x = x + 460
    tree_panel_y = y + 54
    tree_panel_width = overlay_width - 480
    tree_panel_height = overlay_height - 90
    pygame.draw.rect(win, (35, 35, 35), (tree_panel_x - 10, tree_panel_y - 10,
                                          tree_panel_width + 20, tree_panel_height + 20), border_radius=14)
    draw_tree_panel(win, info.get('tree'), tree_panel_x, tree_panel_y, tree_panel_width, tree_panel_height)

    text_x = x + 28
    text_y = y + 54 + board_snapshot_height + 12
    spacing = 24

    move_info = info.get('current_move')
    info_lines = [
        f"Depth: {info.get('depth')}",
        f"Turn: {'WHITE' if info.get('max_player') else 'RED'}",
        f"Move: {move_info['from'] if move_info else '--'} -> {move_info['to'] if move_info else '--'}",
        f"Captured: {move_info['captured'] if move_info else 0}",
        f"Alpha: {info.get('alpha'):.2f}",
        f"Beta: {info.get('beta'):.2f}",
        f"Current Eval: {info.get('current_eval')}",
        f"Best Eval: {info.get('best_eval')}",
        f"Nodes: {info.get('nodes')}",
        f"Prunes: {info.get('prunes')}",
        f"Delay: {AI_DEBUG_STEP_DELAY_MS} ms",
        f"Paused: {'YES' if paused else 'NO'}"
    ]

    for index, line in enumerate(info_lines):
        rendered = DEBUG_FONT.render(line, True, WHITE)
        win.blit(rendered, (text_x, text_y + index * spacing))

    instruction = DEBUG_FONT.render('D = toggle | P = pause | [ = slower | ] = faster', True, (200, 200, 200))
    win.blit(instruction, (x + 18, y + overlay_height - 44))


def process_ai_debug_events():
    global AI_DEBUG_ENABLED, AI_DEBUG_PAUSED, AI_DEBUG_STEP_DELAY_MS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_d:
                AI_DEBUG_ENABLED = not AI_DEBUG_ENABLED
            if event.key == pygame.K_p:
                AI_DEBUG_PAUSED = not AI_DEBUG_PAUSED
            if event.key == pygame.K_LEFTBRACKET:
                AI_DEBUG_STEP_DELAY_MS = min(AI_DEBUG_STEP_DELAY_MS + AI_DEBUG_SPEED_STEP_MS, AI_DEBUG_MAX_DELAY_MS)
            if event.key == pygame.K_RIGHTBRACKET:
                AI_DEBUG_STEP_DELAY_MS = max(AI_DEBUG_STEP_DELAY_MS - AI_DEBUG_SPEED_STEP_MS, AI_DEBUG_MIN_DELAY_MS)


def draw_options_header(win):
    title = TITLE_FONT.render('OPTIONS', True, WHITE)
    win.blit(title, title.get_rect(center=(SETTINGS['window_width'] // 2, 80)))


def get_pause_menu_rects(settings):
    width = settings['window_width']
    height = settings['window_height']
    button_width = 280
    button_height = 60
    button_x = width // 2 - button_width // 2

    resume_rect = pygame.Rect(button_x, height // 2 - 60, button_width, button_height)
    restart_rect = pygame.Rect(button_x, height // 2 + 20, button_width, button_height)
    options_rect = pygame.Rect(button_x, height // 2 + 100, button_width, button_height)
    exit_rect = pygame.Rect(button_x, height // 2 + 180, button_width, button_height)
    return resume_rect, restart_rect, options_rect, exit_rect


def draw_pause_menu(win, settings, hovered_button=None):
    """Draw pause menu overlay with buttons. Returns tuple of button rects for click detection."""
    width = settings['window_width']
    height = settings['window_height']
    
    # Semi-transparent overlay
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    win.blit(overlay, (0, 0))
    
    # Title
    title = TITLE_FONT.render('PAUSED', True, WHITE)
    win.blit(title, title.get_rect(center=(width // 2, height // 2 - 150)))
    
    resume_rect, restart_rect, options_rect, exit_rect = get_pause_menu_rects(settings)
    
    draw_button(win, resume_rect, 'RESUME', active=(hovered_button == 'resume'))
    draw_button(win, restart_rect, 'RESTART', active=(hovered_button == 'restart'))
    draw_button(win, options_rect, 'OPTIONS', active=(hovered_button == 'options'))
    draw_button(win, exit_rect, 'EXIT', active=(hovered_button == 'exit'))
    
    return resume_rect, restart_rect, options_rect, exit_rect


def main_menu(settings):
    global WIN
    hovered_button = None
    while True:
        WIN.fill((15, 15, 15))
        title = TITLE_FONT.render('CHECKERS AI', True, WHITE)
        WIN.blit(title, title.get_rect(center=(settings['window_width'] // 2, 120)))

        start_rect = pygame.Rect(settings['window_width'] // 2 - 140, 220, 280, 60)
        options_rect = pygame.Rect(settings['window_width'] // 2 - 140, 300, 280, 60)
        exit_rect = pygame.Rect(settings['window_width'] // 2 - 140, 380, 280, 60)

        draw_button(WIN, start_rect, 'START GAME', active=(hovered_button == 'start'))
        draw_button(WIN, options_rect, 'OPTIONS', active=(hovered_button == 'options'))
        draw_button(WIN, exit_rect, 'EXIT', active=(hovered_button == 'exit'))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                new_hover = None
                if start_rect.collidepoint(event.pos):
                    new_hover = 'start'
                elif options_rect.collidepoint(event.pos):
                    new_hover = 'options'
                elif exit_rect.collidepoint(event.pos):
                    new_hover = 'exit'
                if new_hover != hovered_button:
                    hovered_button = new_hover
                    if hovered_button:
                        SOUND_MANAGER.play('menu_hover')
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    return 'start'
                if options_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    return 'options'
                if exit_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    pygame.quit()
                    sys.exit()

        pygame.display.update()


def options_menu(settings):
    global WIN
    selected_board_index = BOARD_SIZE_OPTIONS.index(settings['square_size']) if settings['square_size'] in BOARD_SIZE_OPTIONS else 2
    selected_window_index = WINDOW_WIDTH_PRESETS.index(settings['window_width']) if settings['window_width'] in WINDOW_WIDTH_PRESETS else 0
    volume = settings['volume']
    hovered_button = None

    board_minus = pygame.Rect(70, 210, 40, 40)
    board_plus = pygame.Rect(400, 210, 40, 40)
    window_minus = pygame.Rect(70, 310, 40, 40)
    window_plus = pygame.Rect(400, 310, 40, 40)
    volume_minus = pygame.Rect(70, 410, 40, 40)
    volume_plus = pygame.Rect(400, 410, 40, 40)
    apply_rect = pygame.Rect(settings['window_width'] // 2 - 140, 500, 280, 60)
    back_rect = pygame.Rect(settings['window_width'] // 2 - 280, 580, 200, 50)
    quit_rect = pygame.Rect(settings['window_width'] // 2 + 80, 580, 200, 50)

    while True:
        WIN.fill((18, 18, 18))
        draw_options_header(WIN)

        board_rect = pygame.Rect(120, 200, 280, 60)
        pygame.draw.rect(WIN, (40, 40, 40), board_rect, border_radius=14)
        pygame.draw.rect(WIN, WHITE, board_rect, 2, border_radius=14)
        draw_button(WIN, board_minus, '-', active=(hovered_button == 'board_minus'))
        draw_button(WIN, board_plus, '+', active=(hovered_button == 'board_plus'))
        board_text = SMALL_FONT.render(f'Board square size: {BOARD_SIZE_OPTIONS[selected_board_index]} px', True, WHITE)
        WIN.blit(board_text, board_text.get_rect(center=board_rect.center))

        window_rect = pygame.Rect(120, 300, 280, 60)
        pygame.draw.rect(WIN, (40, 40, 40), window_rect, border_radius=14)
        pygame.draw.rect(WIN, WHITE, window_rect, 2, border_radius=14)
        draw_button(WIN, window_minus, '-', active=(hovered_button == 'window_minus'))
        draw_button(WIN, window_plus, '+', active=(hovered_button == 'window_plus'))
        window_text = SMALL_FONT.render(f'Window width: {WINDOW_WIDTH_PRESETS[selected_window_index]} px', True, WHITE)
        WIN.blit(window_text, window_text.get_rect(center=window_rect.center))

        volume_rect = pygame.Rect(120, 400, 280, 60)
        pygame.draw.rect(WIN, (40, 40, 40), volume_rect, border_radius=14)
        pygame.draw.rect(WIN, WHITE, volume_rect, 2, border_radius=14)
        draw_button(WIN, volume_minus, '-', active=(hovered_button == 'volume_minus'))
        draw_button(WIN, volume_plus, '+', active=(hovered_button == 'volume_plus'))
        volume_text = SMALL_FONT.render(f'Volume: {int(volume * 100)}%', True, WHITE)
        WIN.blit(volume_text, volume_text.get_rect(center=volume_rect.center))

        draw_button(WIN, apply_rect, 'APPLY SETTINGS', active=(hovered_button == 'apply'))
        draw_button(WIN, back_rect, 'BACK', active=(hovered_button == 'back'))
        draw_button(WIN, quit_rect, 'EXIT', active=(hovered_button == 'quit'))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                new_hover = None
                if board_minus.collidepoint(event.pos):
                    new_hover = 'board_minus'
                elif board_plus.collidepoint(event.pos):
                    new_hover = 'board_plus'
                elif window_minus.collidepoint(event.pos):
                    new_hover = 'window_minus'
                elif window_plus.collidepoint(event.pos):
                    new_hover = 'window_plus'
                elif volume_minus.collidepoint(event.pos):
                    new_hover = 'volume_minus'
                elif volume_plus.collidepoint(event.pos):
                    new_hover = 'volume_plus'
                elif apply_rect.collidepoint(event.pos):
                    new_hover = 'apply'
                elif back_rect.collidepoint(event.pos):
                    new_hover = 'back'
                elif quit_rect.collidepoint(event.pos):
                    new_hover = 'quit'
                if new_hover != hovered_button:
                    hovered_button = new_hover
                    if hovered_button:
                        SOUND_MANAGER.play('menu_hover')
            if event.type == pygame.MOUSEBUTTONDOWN:
                if board_minus.collidepoint(event.pos) and selected_board_index > 0:
                    SOUND_MANAGER.play('menu_click')
                    selected_board_index -= 1
                if board_plus.collidepoint(event.pos) and selected_board_index < len(BOARD_SIZE_OPTIONS) - 1:
                    SOUND_MANAGER.play('menu_click')
                    selected_board_index += 1
                if window_minus.collidepoint(event.pos) and selected_window_index > 0:
                    SOUND_MANAGER.play('menu_click')
                    selected_window_index -= 1
                if window_plus.collidepoint(event.pos) and selected_window_index < len(WINDOW_WIDTH_PRESETS) - 1:
                    SOUND_MANAGER.play('menu_click')
                    selected_window_index += 1
                if volume_minus.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    volume = max(0.0, volume - 0.1)
                if volume_plus.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    volume = min(1.0, volume + 0.1)
                if apply_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    settings['square_size'] = BOARD_SIZE_OPTIONS[selected_board_index]
                    settings['window_width'] = WINDOW_WIDTH_PRESETS[selected_window_index]
                    settings['volume'] = volume
                    settings['window_width'] = max(settings['window_width'], settings['square_size'] * BOARD_COLS + 40)
                    SOUND_MANAGER.set_volume(volume)  # Update sound manager volume
                    WIN = create_window(settings)
                    pygame.mixer.music.set_volume(volume)
                if back_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    return
                if quit_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
    

def run_game(settings):
    global WIN, SOUND_MANAGER, AI_DEBUG_ENABLED, AI_DEBUG_PAUSED, AI_DEBUG_STEP_DELAY_MS
    WIN = create_window(settings)
    SOUND_MANAGER.set_volume(settings['volume'])
    
    board = Board(square_size=settings['square_size'])
    board_offset_x = max((settings['window_width'] - board.cols * board.square_size) // 2, 0)
    game = Game(WIN, board, ui_height=UI_PANEL_HEIGHT, board_offset_x=board_offset_x)

    def ai_debug_callback(info):
        global AI_DEBUG_STEP_DELAY_MS
        if not AI_DEBUG_ENABLED or info is None:
            return

        draw_ai_debug_overlay(WIN, info, settings, paused=AI_DEBUG_PAUSED)
        pygame.display.update()
        process_ai_debug_events()

        if AI_DEBUG_PAUSED:
            while AI_DEBUG_PAUSED:
                draw_ai_debug_overlay(WIN, info, settings, paused=True)
                pygame.display.update()
                process_ai_debug_events()
                pygame.time.wait(50)
        else:
            pygame.time.wait(AI_DEBUG_STEP_DELAY_MS)

    clock = pygame.time.Clock()
    game_over = False
    game_over_sound_played = False
    paused = False  # Pause state
    
    # Track previous piece counts to detect captures
    prev_red_left = board.red_left
    prev_white_left = board.white_left
    prev_turn = game.turn
    
    ai_response_delay = 0
    AI_RESPONSE_DELAY = 180  # 60 frames = 1 second at 60 FPS
    
    # Window resizing
    resizing = True
    resize_margin = 15
    resize_type = None  

    hovered_button = None
    while True:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        is_resize_right = mouse_pos[0] >= settings['window_width'] - resize_margin
        is_resize_bottom = mouse_pos[1] >= settings['window_height'] - resize_margin
        is_resize_corner = is_resize_right and is_resize_bottom
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Window resize on mouse drag
            if event.type == pygame.MOUSEBUTTONDOWN:
                if is_resize_corner:
                    resize_type = 'corner'
                    resizing = True
                elif is_resize_right:
                    resize_type = 'width'
                    resizing = True
                elif is_resize_bottom:
                    resize_type = 'height'
                    resizing = True
            elif event.type == pygame.MOUSEBUTTONUP:
                resizing = False
                resize_type = None
            elif event.type == pygame.MOUSEMOTION and resizing:
                if resize_type == 'corner':
                    new_width = max(600, event.pos[0])
                    new_height = max(500, event.pos[1])
                    settings['window_width'] = new_width
                    settings['window_height'] = new_height
                elif resize_type == 'width':
                    new_width = max(600, event.pos[0])
                    settings['window_width'] = new_width
                elif resize_type == 'height':
                    new_height = max(500, event.pos[1])
                    settings['window_height'] = new_height
                WIN = create_window(settings)
                board_offset_x = max((settings['window_width'] - board.cols * board.square_size) // 2, 0)
                game.update_window(WIN, board_offset_x)
            
            # Handle ESC key to toggle pause (only during gameplay, not game over)
            if event.type == pygame.KEYDOWN :
                if event.key == pygame.K_ESCAPE:
                    paused = not paused
                if event.key == pygame.K_d:
                    AI_DEBUG_ENABLED = not AI_DEBUG_ENABLED
                if event.key == pygame.K_p:
                    AI_DEBUG_PAUSED = not AI_DEBUG_PAUSED
                if event.key == pygame.K_LEFTBRACKET:
                    AI_DEBUG_STEP_DELAY_MS = min(AI_DEBUG_STEP_DELAY_MS + AI_DEBUG_SPEED_STEP_MS, AI_DEBUG_MAX_DELAY_MS)
                if event.key == pygame.K_RIGHTBRACKET:
                    AI_DEBUG_STEP_DELAY_MS = max(AI_DEBUG_STEP_DELAY_MS - AI_DEBUG_SPEED_STEP_MS, AI_DEBUG_MIN_DELAY_MS)
            
            # Handle pause menu hover
            if event.type == pygame.MOUSEMOTION and paused :
                resume_rect, restart_rect, options_rect, exit_rect = get_pause_menu_rects(settings)
                new_hover = None
                if resume_rect.collidepoint(event.pos):
                    new_hover = 'resume'
                elif restart_rect.collidepoint(event.pos):
                    new_hover = 'restart'
                elif options_rect.collidepoint(event.pos):
                    new_hover = 'options'
                elif exit_rect.collidepoint(event.pos):
                    new_hover = 'exit'
                if new_hover != hovered_button:
                    hovered_button = new_hover
                    if hovered_button:
                        SOUND_MANAGER.play('menu_hover')
            
            # Handle pause menu button clicks
            if event.type == pygame.MOUSEBUTTONDOWN and paused :
                resume_rect, restart_rect, options_rect, exit_rect = get_pause_menu_rects(settings)
                if resume_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    paused = False
                elif restart_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    return 'restart'
                elif options_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    options_menu(settings)
                    WIN = create_window(settings)
                elif exit_rect.collidepoint(event.pos):
                    SOUND_MANAGER.play('menu_click')
                    return 'exit'
            
            # Normal gameplay events (only if not paused)
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over and not paused:
                pos = pygame.mouse.get_pos()
                row, col = get_row_col_from_mouse(pos, game.board_offset_x, game.board_offset_y, game.board.square_size)
                if row is not None:
                    # Track if this is a valid human move
                    old_turn = game.turn
                    game.select(row, col)
                    
                    # If turn changed, a move was made by the human
                    if old_turn != game.turn and old_turn == RED:
                        SOUND_MANAGER.play('human_move')
                        
                        # Check if pieces were captured
                        if game.board.red_left < prev_red_left:
                            SOUND_MANAGER.play('ai_capture')  # AI captured human's piece
                            prev_red_left = game.board.red_left
                        elif game.board.white_left < prev_white_left:
                            SOUND_MANAGER.play('human_capture')  # Human captured AI's piece
                            prev_white_left = game.board.white_left
                        
                        prev_turn = game.turn
                        # Start delay before AI can respond
                        ai_response_delay = AI_RESPONSE_DELAY
                        
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_RETURN:
                    return 'menu'

        if ai_response_delay > 0 and not paused:
            ai_response_delay -= 1

        if not game_over and not paused:
            if game.turn == WHITE and ai_response_delay == 0:
                # AI's turn
                _, new_board, _ = minimax(
                    game.get_board(),
                    4,
                    WHITE,
                    game,
                    debug=AI_DEBUG_ENABLED,
                    debug_callback=ai_debug_callback,
                    stats={'nodes': 0, 'prunes': 0}
                )
                game.ai_move(new_board)
                SOUND_MANAGER.play('ai_move')
                
                # Check if AI captured a piece
                if game.board.red_left < prev_red_left:
                    SOUND_MANAGER.play('ai_capture')  
                    prev_red_left = game.board.red_left

            winner = game.winner()
            if winner is not None and not game_over:
                game_over = True
                game_over_sound_played = False 
        WIN.fill((18, 18, 18))
        game.update()
        draw_top_panel(WIN, game, settings)

        if game_over:
            draw_game_over(WIN, game.winner(), settings, SOUND_MANAGER, play_sound=not game_over_sound_played)
            game_over_sound_played = True
        
        # Draw pause menu if paused
        if paused and not game_over:
            draw_pause_menu(WIN, settings, hovered_button)

        # Draw resize indicators
        if is_resize_corner:
            pygame.draw.polygon(WIN, (100, 200, 100), [
                (settings['window_width'], settings['window_height']),
                (settings['window_width'] - 15, settings['window_height']),
                (settings['window_width'], settings['window_height'] - 15)
            ])
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZENWSE)
        elif is_resize_right:
            pygame.draw.line(WIN, (150, 200, 150), (settings['window_width'] - 2, 0),
                            (settings['window_width'] - 2, settings['window_height']), 4)
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZEWE)
        elif is_resize_bottom:
            pygame.draw.line(WIN, (150, 200, 150), (0, settings['window_height'] - 2),
                            (settings['window_width'], settings['window_height'] - 2), 4)
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZENS)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        pygame.display.update()


def main():
    while True:
        choice = main_menu(SETTINGS)
        if choice == 'start':
            result = run_game(SETTINGS)
            if result == 'restart':
                continue
        elif choice == 'options':
            options_menu(SETTINGS)
        else:
            pygame.quit()
            sys.exit()


if __name__ == '__main__':
    main()
