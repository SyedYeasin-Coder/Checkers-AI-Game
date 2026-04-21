from copy import deepcopy
import pygame

RED = (255,0,0)
WHITE = (255, 255, 255)

def minimax(position, depth, max_player, game, alpha=float('-inf'), beta=float('inf'),
            debug=False, debug_callback=None, stats=None, move_info=None):
    if stats is None:
        stats = {'nodes': 0, 'prunes': 0}

    stats['nodes'] += 1
    node = {
        'eval': None,
        'move': move_info,
        'player': 'MAX' if max_player else 'MIN',
        'alpha': alpha,
        'beta': beta,
        'pruned': False,
        'children': []
    }

    if depth == 0 or position.winner() != None:
        evaluation = position.evaluate()
        node['eval'] = evaluation
        if debug and debug_callback:
            debug_callback({
                'depth': depth,
                'max_player': max_player,
                'alpha': alpha,
                'beta': beta,
                'current_eval': evaluation,
                'best_eval': evaluation,
                'current_move': move_info,
                'best_move': None,
                'nodes': stats['nodes'],
                'prunes': stats['prunes'],
                'position': position,
                'tree': node
            })
        return evaluation, position, node
    
    if max_player:
        maxEval = float('-inf')
        best_move = None
        best_move_info = None
        for new_board, child_move_info in get_all_moves(position, WHITE, game):
            evaluation, _, child_tree = minimax(new_board, depth-1, False, game,
                                                alpha, beta, debug, debug_callback, stats, child_move_info)
            node['children'].append(child_tree)
            if evaluation > maxEval:
                maxEval = evaluation
                best_move = new_board
                best_move_info = child_move_info

            node['eval'] = maxEval
            if debug and debug_callback:
                debug_callback({
                    'depth': depth,
                    'max_player': max_player,
                    'alpha': alpha,
                    'beta': beta,
                    'current_eval': evaluation,
                    'best_eval': maxEval,
                    'current_move': child_move_info,
                    'best_move': best_move_info,
                    'nodes': stats['nodes'],
                    'prunes': stats['prunes'],
                    'position': position,
                    'tree': node
                })
            
            alpha = max(alpha, evaluation)
            if beta <= alpha:
                node['pruned'] = True
                node['children'].append({
                    'eval': None,
                    'move': {'from': None, 'to': None},
                    'player': 'MIN',
                    'alpha': alpha,
                    'beta': beta,
                    'pruned': True,
                    'children': []
                })
                stats['prunes'] += 1
                break  # Beta cutoff
        
        node['move'] = best_move_info
        return maxEval, best_move, node
    else:
        minEval = float('inf')
        best_move = None
        best_move_info = None
        for new_board, child_move_info in get_all_moves(position, RED, game):
            evaluation, _, child_tree = minimax(new_board, depth-1, True, game,
                                                alpha, beta, debug, debug_callback, stats, child_move_info)
            node['children'].append(child_tree)
            if evaluation < minEval:
                minEval = evaluation
                best_move = new_board
                best_move_info = child_move_info

            node['eval'] = minEval
            if debug and debug_callback:
                debug_callback({
                    'depth': depth,
                    'max_player': max_player,
                    'alpha': alpha,
                    'beta': beta,
                    'current_eval': evaluation,
                    'best_eval': minEval,
                    'current_move': child_move_info,
                    'best_move': best_move_info,
                    'nodes': stats['nodes'],
                    'prunes': stats['prunes'],
                    'position': position,
                    'tree': node
                })
            
            beta = min(beta, evaluation)
            if beta <= alpha:
                node['pruned'] = True
                node['children'].append({
                    'eval': None,
                    'move': {'from': None, 'to': None},
                    'player': 'MAX',
                    'alpha': alpha,
                    'beta': beta,
                    'pruned': True,
                    'children': []
                })
                stats['prunes'] += 1
                break  
        
        node['move'] = best_move_info
        return minEval, best_move, node


def simulate_move(piece, move, board, game, skip):
    board.move(piece, move[0], move[1])
    if skip:
        skip_pieces_in_board = []
        for skip_piece in skip:
            piece_at_pos = board.get_piece(skip_piece.row, skip_piece.col)
            if piece_at_pos != 0:
                skip_pieces_in_board.append(piece_at_pos)
        if skip_pieces_in_board:
            board.remove(skip_pieces_in_board)

    return board


def get_all_moves(board, color, game):
    moves = []

    for piece in board.get_all_pieces(color):
        valid_moves = board.get_valid_moves(piece)
        for move, skip in valid_moves.items():
            temp_board = deepcopy(board)
            temp_piece = temp_board.get_piece(piece.row, piece.col)
            temp_skip = []
            for skip_piece in skip:
                temp_skip_piece = temp_board.get_piece(skip_piece.row, skip_piece.col)
                if temp_skip_piece != 0:
                    temp_skip.append(temp_skip_piece)
            new_board = simulate_move(temp_piece, move, temp_board, game, temp_skip)
            move_info = {
                'from': (piece.row, piece.col),
                'to': move,
                'color': color,
                'captured': len(skip)
            }
            moves.append((new_board, move_info))
    
    return moves