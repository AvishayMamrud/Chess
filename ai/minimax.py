import math
import random
from utils.color import Color
from utils.piece_type import PieceType

def score_entropy(scores):
    max_s = max(scores)
    exp_scores = [math.exp(s - max_s) for s in scores] 
    total = sum(exp_scores)
    probs = [e / total for e in exp_scores]
    H = 0.0
    for p in probs:
        if p > 0:
            H -= p * math.log(p)
    return H

def minimax(board, depth, alpha, beta, maximizing, color):
    if depth == 0 or board.is_terminal():
        return board.evaluate()
    
    moves = list(board.generate_legal_moves(color))
    # print(moves)
    recovery_data = board.get_fields_for_recovery()
    if maximizing:
        value = float('-inf')
        for from_pos, to_pos in moves:
            actual_moves = board.move(from_pos, to_pos)
            if board.is_awaiting_promotion():
                temp_recovery_data = board.get_fields_for_recovery()
                for ptype in (PieceType.QUEEN, PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP):
                    try:
                        board.promote(ptype)
                        value = max(value, minimax(board, depth - 1, alpha, beta, False, Color.BLACK))
                        alpha = max(alpha, value)
                        board.restore_fields(temp_recovery_data, [(to_pos, None)])
                        if beta <= alpha: break
                    except Exception as e:
                        print("from - %s. to - %s. color - %d" % (from_pos, to_pos, color))
                        raise e
                board.restore_fields(recovery_data, actual_moves)
                if beta <= alpha: break
            else:
                value = max(value, minimax(board, depth - 1, alpha, beta, False, Color.BLACK))
                alpha = max(alpha, value)
                board.restore_fields(recovery_data, actual_moves)
                if beta <= alpha: break
        return value
    else:
        value = float('inf')
        for from_pos, to_pos in moves:
            actual_moves = board.move(from_pos, to_pos)
            if board.is_awaiting_promotion():
                temp_recovery_data = board.get_fields_for_recovery()
                for ptype in (PieceType.QUEEN, PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP):
                    try:
                        board.promote(ptype)
                        value = min(value, minimax(board, depth - 1, alpha, beta, True, Color.WHITE))
                        alpha = min(alpha, value)
                        board.restore_fields(temp_recovery_data, [(to_pos, None)])
                        if beta <= alpha: break
                    except Exception as e:
                        print("from - %s. to - %s. color - %d" % (from_pos, to_pos, color))
                        raise e
                board.restore_fields(recovery_data, actual_moves) 
                if beta <= alpha: break
            else:
                value = min(value, minimax(board, depth - 1, alpha, beta, True, Color.WHITE))
                beta = min(beta, value)
                board.restore_fields(recovery_data, actual_moves)
                if beta <= alpha: break
        return value
    
def choose_move_entropy_temprature(board, depth, base_temp=0.01, scale=1.0): 
    maximizing = board.get_color_turn() == Color.WHITE
    next_color = Color.BLACK if maximizing else Color.WHITE
    moves = list(board.generate_legal_moves(board.get_color_turn()))
    # print('\n'.join(['%d, %d -> %d, %d' % (m[0][0], m[0][1], m[1][0], m[1][1]) for m in moves]))
    if not moves:
        return None, None, None
    
    root_scores = []
    promote_types_for_moves = dict()
    recovery_data = board.get_fields_for_recovery()

    for i, (from_pos, to_pos) in enumerate(moves): 
        actual_moves = board.move(from_pos, to_pos)
        if board.is_awaiting_promotion():
            temp_recovery_data = board.get_fields_for_recovery()
            best_score = float('-inf') if maximizing else float('inf') 
            for ptype in (PieceType.QUEEN, PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP):
                board.promote(ptype)
                score = minimax(board, depth - 1, float('-inf'), float('inf'), not maximizing, next_color)
                if maximizing and best_score < score:
                    best_score = score
                    promote_types_for_moves[i] = ptype
                elif not maximizing and best_score > score:
                    best_score = score
                    promote_types_for_moves[i] = ptype
                board.restore_fields(temp_recovery_data, [(to_pos, None)]) 
            root_scores.append(best_score)
            board.restore_fields(recovery_data, actual_moves)
        else:
            score = minimax(board, depth - 1, float('-inf'), float('inf'), not maximizing, next_color)
            root_scores.append(score)
            board.restore_fields(recovery_data, actual_moves)
    
    if not maximizing:
        root_scores = [-s for s in root_scores]
    H = score_entropy(root_scores)
    T = 0.00001 #base_temp + scale * H
    max_s = max(root_scores)
    expos = [s / T - max_s / T for s in root_scores]
    exp_scores = [math.exp(expo) for expo in expos] 
    total = sum(exp_scores)
    probs = [e / total for e in exp_scores]
    
    r = random.random()
    acum = 0.0
    for i, p in enumerate(probs):
        acum += p
        if r < acum:
            return moves[i], root_scores[i], promote_types_for_moves.get(i, None)
    return moves[0], root_scores[0], promote_types_for_moves.get(0, None)