import time
from .board import Board
from utils.state import State
from utils.color import Color
import ai.minimax as mm

class Game:
    def __init__(self):
        self.board = Board() 
        self.potential_moves = []
        self.eaten = dict()
        self.eaten[Color.WHITE] = []
        self.eaten[Color.BLACK] = []
        self.threefold_tracking = dict()
        self.threefold_repetition = False

    def new_game(self, gameLayout=None):
        if gameLayout:
            self.board = Board.from_fen(gameLayout)
        else:
            self.board = Board()

    def get_moves(self, pos):
        start_time = time.time()
        captures, others = self.board.get_moves(pos)
        captures.extend(others)
        self.potential_moves = captures
        end_time = time.time()
        return captures

    def move(self, from_pos, to_pos, ai_move = False):
        if not ai_move and not tuple(to_pos) in self.potential_moves: 
            return []
        moves = self.board.move(from_pos, to_pos)
        z_hash = self.board._hash
        # if z_hash != self.board._hash:
        #    raise Exception("wrong continuously updated hash")
        self.threefold_tracking[z_hash] = self.threefold_tracking.get(z_hash, 0) + 1 
        if self.threefold_tracking[z_hash] >= 3:
            self.threefold_repetition = True
        else:
            self.threefold_repetition = False
        self.state = self.board.get_state()
        if not ai_move:
            print(self.board)
        return moves

    def get_state(self):
        return self.board.get_state()

    def promote(self, piece_type_to_promote):
        self.board.promote(piece_type_to_promote)

    def can_draw(self):
        return self.threefold_repetition or self.board.can_draw()

    def get_ai_move(self):
        (from_pos, to_pos), score, piece_type_to_promote = mm.choose_move_entropy_temprature(self.board, 4)
        res = self.move(from_pos, to_pos, True)
        if self.board.is_awaiting_promotion():
            if not piece_type_to_promote:
                raise Exception("if chose to advance pawn to last row, an opted promotion must be provided by the minimax module!")
            self.board.promote(piece_type_to_promote)
        return res

    def move_randomly(self):
        mm.move_randomly(self.board, 7)