# -*- coding: utf-8 -*-
import os
from .pieces import *
from utils.color import Color
from utils.state import State
from utils.piece_type import PieceType
from copy import deepcopy
import random
class Board(object):
    HORSE_DIRS =(
       (1, 2),
       (-1, 2), 
       (1, -2), 
       (-1, -2),
       (2, 1),
       (-2, 1),
       (2, -1),
       (-2, -1),
    )
    ALL_DIRS =(
       (1, 0),
       (-1, 0),
       (0, 1),
       (0, -1),
       (1, 1),
       (-1, 1),
       (1, -1),
       (-1, -1),
    )
    os.system('')
    
    RESET = '\033[0m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    
    Z_black_move_random = random.getrandbits(64)
    Z_castle_randoms = [[0] * 2] * 2
    Z_castle_randoms[0][0] = random.getrandbits(64)
    Z_castle_randoms[0][1] = random.getrandbits(64)
    Z_castle_randoms[1][0] = random.getrandbits(64)
    Z_castle_randoms[1][1] = random.getrandbits(64)
    Z_en_pessant = [0] * 8
    Z = dict()
    for f in range(8):
        Z_en_pessant[f] = random.getrandbits(64)
    for char in "prnbqkPRNBQK":
        Z[char] = [[0] * 8] * 8
        for i in range(8):
            for j in range(8):
                Z[char][i][j] = random.getrandbits(64)

    def __init__(self):
        white_king = King(Color.WHITE,(0, 4))
        black_king = King(Color.BLACK,(7, 4)) 
        self._board = [None] * 8
        self._board[0] = [
            Rook(Color.WHITE,(0, 0)),
            Knight(Color.WHITE,(0, 1)),
            Bishop(Color.WHITE,(0, 2)), 
            Queen(Color.WHITE,(0, 3)), 
            white_king,
            Bishop(Color.WHITE,(0, 5)),
            Knight(Color.WHITE,(0, 6)), 
            Rook(Color.WHITE,(0, 7))
        ]
        self._board[1] = [Pawn(Color.WHITE, (1, i)) for i in range(8)]
        self._board[2] = [None] * 8
        self._board[3] = [None] * 8
        self._board[4] = [None] * 8
        self._board[5] = [None] * 8
        self._board[6] = [Pawn(Color.BLACK, (6, i)) for i in range(8)]
        self._board[7] = [
            Rook(Color.BLACK,(7, 0)), 
            Knight(Color.BLACK,(7, 1)), 
            Bishop(Color.BLACK,(7, 2)), 
            Queen(Color.BLACK,(7, 3)),
            black_king,
            Bishop(Color.BLACK,(7, 5)), 
            Knight(Color.BLACK,(7, 6)),
            Rook(Color.BLACK,(7, 7))
        ]
        self._kings = [white_king, black_king]
        self._pieces = [
            [x for x in self._board[0]],
            [x for x in self._board[6]]
        ]
        self._pieces[0].extend([x for x in self._board[1]]) 
        self._pieces[1].extend([x for x in self._board[7]])
        self._color_turn = Color.WHITE
        self._can_white_castle_right = True
        self._can_white_castle_left = True
        self._can_black_castle_right = True
        self._can_black_castle_left = True
        self._state = State.REGULAR
        self._capture_or_move_pawn = 0
        self._en_pessant = -100
        self._awaiting_promotion_selection = None
        self._eaten = []
        self._hash = self.get_zobrist_hash()
        print(self)

    @classmethod
    def from_fen(cls, fen_string):
        """
            Create a Board instance from a FEN (Forsyth-Edwards Notation) string.
            FEN format: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

            Args:
                fen_string (str): A valid FEN string

            Returns:
                Board: A new Board instance with pieces placed according to the FEN

            Example:
                board = Board.from_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        """
        # Parse FEN string
        fen_parts = fen_string.split()
        piece_placement = fen_parts[0]
        active_color = fen_parts[1] if len(fen_parts) > 1 else 'w'
        castling_rights = fen_parts[2] if len(fen_parts) > 2 else '-'
        en_passant = fen_parts[3] if len(fen_parts) > 3 else '-'
        halfmove_clock = int(fen_parts[4]) if len(fen_parts) > 4 else 0
        fullmove_number = int(fen_parts[5]) if len(fen_parts) > 5 else 1
        
        # FEN to piece character mapping
        piece_chars = {
            'p': Pawn, 'n': Knight, 'b': Bishop, 'r': Rook, 'q': Queen, 'k': King,
        }
        
        # Create empty board
        board = cls.__new__(cls)
        board._board = [None] * 8
        for i in range(8):
            board._board[i] = [None] * 8
        
        # Place pieces from FEN
        white_king = None
        black_king = None
        white_pieces = []
        black_pieces = []
        
        rows = piece_placement.split('/')
        for row_idx, row in enumerate(rows):
            col_idx = 0
            for char in row:
                if char.isdigit():
                    col_idx += int(char)
                else:
                    color = Color.WHITE if char.isupper() else Color.BLACK
                    piece_class = piece_chars[char.lower()]
                    position = (row_idx, col_idx)
                    piece = piece_class(color, position)
                    board._board[row_idx][col_idx] = piece
                    
                    if piece_class == King:
                        if color == Color.WHITE:
                            white_king = piece
                        else:
                            black_king = piece
                    
                    if color == Color.WHITE:
                        white_pieces.append(piece)
                    else:
                        black_pieces.append(piece)
                    
                    col_idx += 1
        
        board._kings = [white_king, black_king]
        board._pieces = [white_pieces, black_pieces]
        
        # Set color turn
        board._color_turn = Color.WHITE if active_color == 'w' else Color.BLACK
        
        # Set castling rights
        board._can_white_castle_right = 'K' in castling_rights
        board._can_white_castle_left = 'Q' in castling_rights
        board._can_black_castle_right = 'k' in castling_rights
        board._can_black_castle_left = 'q' in castling_rights
        
        # Set en passant (stores only the file/column, row is predetermined)
        if en_passant != '-':
            col = ord(en_passant[0]) - ord('a')
            board._en_pessant = col
        else:
            board._en_pessant = -100
        
        # Initialize other attributes
        board._state = State.REGULAR
        board._capture_or_move_pawn = halfmove_clock
        board._awaiting_promotion_selection = None
        board._eaten = []
        board._hash = board.get_zobrist_hash()
        
        print(board)
        return board
    
    def __repr__(self):
        return self.__str__()

    def __str__(self):
        lines = []
        lines.append("+" + "+".join(["---"] * 8) + "+")
        for i in range(8):
            row_pieces = []
            for x in self._board[i][::-1]:  # Reverse for correct orientation
                if x is not None:
                    color_code = Board.RED if x.color == Color.BLACK else Board.GREEN
                    row_pieces.append(color_code + str(x) + Board.RESET)
                else:
                    row_pieces.append(' ')
            lines.append("| " + " | ".join(row_pieces) + " |")
            lines.append("+" + "+".join(["---"] * 8) + "+")
        return "\n".join(lines)
    
    def get_piece(self, position):
        y, x = position
        return self._board[y][x]
    
    def is_available(self, position, color):
        if self.is_legal(position):
            pc = self.get_piece(position)
            return not pc or pc.color != color
        return False
    
    def get_moves(self, pos):
        captures, others = self.get_piece(pos).get_moves(self)
        return self.remove_illegal_moves(pos, captures), self.remove_illegal_moves(pos, others)
    
    def remove_illegal_moves(self, from_pos, moves):
        """
            remove moves that keep the king of the same color in check or put him in check.
        """
        # new_board = deepcopy(self)
        my_color = self._color_turn
        king_pos = self.get_king_position(my_color)
        i = 0
        while i < len(moves):
            move = moves[i]
            piece = self.get_piece(from_pos)
            self.set_position(from_pos, None)
            eaten_piece = self.set_position(move, piece)
            kp = king_pos if king_pos != tuple(from_pos) else move
            if self.is_under_threat(my_color, kp):
                del moves[i]
            else:
                i += 1
            self.set_position(move, eaten_piece)
            self.set_position(from_pos, piece)
        return moves
    
    def set_position(self, pos, piece_to_set): 
        eaten_piece = self._board[pos[0]][pos[1]]
        self._board[pos[0]][pos[1]] = piece_to_set
        piece_to_set is None or piece_to_set.set_position(pos) 
        return eaten_piece

    def move(self, from_pos, to_pos):
        from_piece = self.get_piece(from_pos)
        to_piece = self.get_piece(to_pos)
        if from_piece is None:
            raise Exception("Move an actual piece please")
        if self._color_turn == from_piece.color:
            # if self.get_zobrist_hash() != self._hash:
            #    raise Exception("wrong continuously updated hash")
            # else:
            #    print("past move check1")
            self.set_position(to_pos, from_piece)
            self.set_position(from_pos, None)

            self.update_zobrist_hash(from_pos, to_pos, str(from_piece)) 
            # print("[CONTINUOUSLY UPDATED HASH] MOVE")
            moves = []
            if not to_piece is None:
                moves.append([to_pos, None])
                self.update_zobrist_hash(to_pos, None, str(to_piece))
                # print("[CONTINUOUSLY UPDATED HASH] - CAPTURE")
                self._pieces[0 if to_piece.color == Color.WHITE else 1].remove(to_piece)
                self._eaten.append(to_piece)
                self.reset_capture_or_move_pawn()
            elif from_piece.is_pawn() and self.is_en_pessant(to_pos, from_piece.color):
                # self._hash self.get__zobrist hash()
                moves.append([(from_pos[0], to_pos[1]), None])
                to_piece = self.get_piece((from_pos[0], to_pos[1]))
                self.update_zobrist_hash((from_pos[0], to_pos[1]), None, str(to_piece))
                # print("[CONTINUOUSLY UPDATED HASH] - EN PESSANT CAPTURE")
                self._eaten.append(to_piece)
                self.set_position((from_pos[0], to_pos[1]), None)
                self._pieces[0 if to_piece.color == Color.WHITE else 1].remove(to_piece)
                self.reset_capture_or_move_pawn()
            # if self.get_zobrist_hash() != self._hash:
            # raise Exception("wrong continuously updated hash")
            # else:
            # print("past move check2")
            after_moves = from_piece.after_move(self, from_pos, to_pos)
            moves.extend(after_moves)
            self.update_state()
            return moves
        else:
            print(self)
            print("from %s. to - %s. color turn - %d. piece color - %d" % (from_pos, to_pos, self._color_turn, from_piece.color)) 
            raise Exception("Please wait for your turn!")
        
    def toggle_color_turn(self):
        self._color_turn = Color.BLACK if self._color_turn == Color.WHITE else Color.WHITE
        self.set_en_pessant(-100)
        self._hash ^= self.Z_black_move_random
        # print("[CONTINUOUSLY UPDATED HASH] TURN SWITCH")
        # if self.get_zobrist_hash() != self._hash:
        # raise Exception("wrong continuously updated hash")

    def get_color_turn(self):
        return self._color_turn
    
    def get_state(self):
        return self._state
    
    def can_castle_right(self):
        if self._color_turn == Color.WHITE: 
            return self._can_white_castle_right
        else:
            return self._can_black_castle_right

    def can_castle_left(self):
        if self._color_turn == Color.WHITE:
            return self._can_white_castle_left
        else:
            return self._can_black_castle_left

    def set_can_white_castle_right(self):
        if self._can_white_castle_right:
            self._hash ^= self.Z_castle_randoms[0][0]
            self._can_white_castle_right = False
            # print("[CONTINUOUSLY UPDATED HASH] - CASTLE WHITE RIGHT")
            # if self.get_zobrist_hash() != self._hash:
            #    raise Exception("wrong continuously updated hash")

    def set_can_white_castle_left(self):
        if self._can_white_castle_left:
            self._hash ^= self.Z_castle_randoms[0][1] 
            self._can_white_castle_left = False
            # print("[CONTINUOUSLY UPDATED HASH] - CASTLE WHITE LEFT")
            # if self.get_zobrist_hash() != self._hash:
            #    raise Exception("wrong continuously updated hash")

    def set_can_black_castle_right(self):
        if self._can_black_castle_right:
            self._hash ^= self.Z_castle_randoms[1][0]
            self._can_black_castle_right = False
            # print("[CONTINUOUSLY UPDATED HASH] - CASTLE BLACK RIGHT")
            # if self.get_zobrist_hash() != self._hash:
            #    raise Exception("wrong continuously updated hash")

    def set_can_black_castle_left(self):
        if self._can_black_castle_left:
            self._hash ^= self.Z_castle_randoms[1][1]
            self._can_black_castle_left = False
            # print("[CONTINUOUSLY UPDATED HASH] - CASTLE BLACK LEFT")
            # if self.get_zobrist hash() != self._hash:
            #    raise Exception("wrong continuously updated hash")

    def update_state(self):
        if not self._awaiting_promotion_selection is None: 
            self._state = State.SELECT_PROMOTION
            return
        ind = 0 if self._color_turn == Color.WHITE else 1
        king_pos = self.get_king_position(self._color_turn)
        if self.is_under_threat(self._color_turn, king_pos):
            found = False
            for piece in self._pieces[ind]:
                captures, silents = self.get_moves(piece.get_position())
                if len(captures) + len(silents) > 0:
                    found = True
                    break
            if not found:
                self._state = State.WHITE_MATE if self._color_turn == Color.WHITE else State.BLACK_MATE
            else:
                self._state = State.WHITE_IN_CHECK if self._color_turn == Color.WHITE else State.BLACK_IN_CHECK
        else:
            found = False
            for piece in self._pieces[ind]:
                if len(self.get_moves(piece.get_position())) > 0: 
                    found = True
                    break
            if not found:
                self._state = State.STALEMATE
            else:
                self._state = State.REGULAR

    def is_under_threat(self, my_color, position): 
        #king_pos = self.get_king_position(my_color) 
        for dir in Board.HORSE_DIRS:
            pos = (position[0] + dir[0], position[1] + dir[1]) 
            if not self.is_legal(pos):
                continue
            piece = self.get_piece(pos)
            if not piece is None and piece.color != my_color and piece.can_attack(position):
                return True

        for dir in Board.ALL_DIRS:
            i = 1
            piece = None
            while piece is None:
                pos = (position[0] + dir[0] * i, position[1] + dir[1] * i)
                if not self.is_legal(pos):
                    break
                piece = self.get_piece(pos)
                i += 1
                if not piece is None and piece.color != my_color and piece.can_attack(position):
                    return True
        return False
    
    def is_legal(self, pos):
        return 0 <= pos[0] < 8 and 0 <= pos[1] < 8
    
    def get_king_position(self, color):
        return self._kings[0 if color == Color.WHITE else 1].get_position()
    
    def reset_capture_or_move_pawn(self):
        self._capture_or_move_pawn = 0
    
    def increase_capture_or_move_pawn(self): 
        self._capture_or_move_pawn += 1
    
    def get_zobrist_hash(self):
        h = 0
        for i, r in enumerate(self._board): 
            for j, c in enumerate(r):
                if not c is None:
                    h ^= Board.Z[str(c)][i][j]
        if self._color_turn == Color.BLACK:
            h ^= Board.Z_black_move_random 
        if self._can_white_castle_right:
            h ^= Board.Z_castle_randoms[0][0] 
        if self._can_white_castle_left:
            h ^= Board.Z_castle_randoms[0][1]
        if self._can_black_castle_right:
            h ^= Board.Z_castle_randoms[1][0]
        if self._can_black_castle_left:
            h ^= Board.Z_castle_randoms[1][1]
        if not self._en_pessant < 0:
            h ^= Board.Z_en_pessant[self._en_pessant]
        return h
    
    def update_zobrist_hash(self, from_pos, to_pos, char):
        if type(from_pos) == int:
            # from_pos is a PieceType in case of a pawn promotion
            promotion_char = self.get_char_by_piecetype_and_color(from_pos, self._color_turn)
            self._hash ^= Board.Z[char][to_pos[0]][to_pos[1]]
            self._hash ^= Board.Z[promotion_char][to_pos[0]][to_pos[1]]
        elif to_pos is None:
            # to_pos is None in case of a capture
            self._hash ^= Board.Z[char][from_pos[0]][from_pos[1]]
        else:
            # move
            self._hash ^= Board.Z[char][from_pos[0]][from_pos[1]]
            self._hash ^= Board.Z[char][to_pos[0]][to_pos[1]]
    
    def get_char_by_piecetype_and_color(self, ptype, color):
        char = ''
        if ptype == PieceType.QUEEN:
            char = 'q'
        elif ptype == PieceType.ROOK:
            char = 'r'
        elif ptype == PieceType.KNIGHT:
            char = 'n'
        elif ptype == PieceType.BISHOP:
            char = 'b'
        elif ptype == PieceType.PAWN:
            char = 'p'
        elif ptype == PieceType.KING:
            char = 'k'
        else:
            raise Exception("Illegal piece type")
        return char if color == Color.BLACK else char.upper()
    
    def set_en_pessant(self, file_num):
        switched = False
        # update hash continuously
        if self._en_pessant >= 0:
            self._hash ^= Board.Z_en_pessant[self._en_pessant] 
        if file_num >= 0:
            self._hash ^= Board.Z_en_pessant[file_num]
            switched = True
        self._en_pessant = file_num
        # if switched:
        #    print("[CONTINUOUSLY UPDATED HASH] EN PESSANT")
        #       if self.get_zobrist_hash() != self._hash:
        #           raise Exception("wrong continuously updated hash")
    
    def is_en_pessant(self, pos, attacker_color): 
        en_pessant_row = 2 if attacker_color == Color.BLACK else 5
        return self._en_pessant == pos[1] and en_pessant_row == pos[0]
    
    def set_await_promotion(self, position):
        self._awaiting_promotion_selection = position
    
    def promote(self, piece_type_to_promote):
        y, x = self._awaiting_promotion_selection
        piece_to_remove = self.get_piece(self._awaiting_promotion_selection)
        ret = [
           (tuple(self._awaiting_promotion_selection), None),
           (piece_type_to_promote, tuple(self._awaiting_promotion_selection))
        ]
        self._pieces[0 if self._color_turn == Color.WHITE else 1].remove(piece_to_remove)
        self._eaten.append(piece_to_remove)
        
        if piece_type_to_promote == PieceType.QUEEN:
            self._board[y][x] = Queen(self._color_turn, self._awaiting_promotion_selection)
        elif piece_type_to_promote == PieceType.KNIGHT:
            self._board[y][x] == Knight(self._color_turn, self._awaiting_promotion_selection)
        elif piece_type_to_promote == PieceType.BISHOP: 
            self._board[y][x] = Bishop(self._color_turn, self._awaiting_promotion_selection)
        elif piece_type_to_promote == PieceType.ROOK:
            self._board[y][x] = Rook(self._color_turn, self._awaiting_promotion_selection)
        else:
            raise Exception("Illegal promotion.")
        self.update_zobrist_hash(piece_type_to_promote, self._awaiting_promotion_selection, str(piece_to_remove))
        # print("[CONTINUOUSLY UPDATED HASH] — PROMOTION")
        # if self.get_zobrist_hash() != self._hash:
        #    raise Exception("wrong continuously updated hash") 
        self._pieces[0 if self._color_turn == Color.WHITE else 1].append(self.get_piece(self._awaiting_promotion_selection)) 
        self._awaiting_promotion_selection = None
        self.toggle_color_turn()
        self.update_state()
        return ret

    def can_draw(self):
        return self._capture_or_move_pawn >= 100
        
    def generate_legal_moves(self, color):
        silent_moves = dict()
        if color != self._color_turn:
            raise Exception("call to generate the current color turn") 
        
        for piece in self._pieces[0 if self._color_turn == Color.WHITE else 1]: 
            from_pos = piece.get_position()
            if not self.get_piece(from_pos):
                print(self)
                raise Exception("from %s is empty. %s's turn. piece - %s" % (from_pos, "BLACK" if self._color_turn == Color.BLACK else "WHITE", piece.__repr__()))
            captures, others = self.get_moves(from_pos)
            silent_moves[tuple(from_pos)] = others
            for mv in captures:
                yield from_pos, mv
        for from_pos, moves in silent_moves.items(): 
            for mv in moves:
                yield from_pos, mv
    
    def get_fields_for_recovery(self):
        return (
            self._color_turn,
            self._can_white_castle_right, 
            self._can_white_castle_left, 
            self._can_black_castle_right,
            self._can_black_castle_left,
            self._state,
            self._capture_or_move_pawn,
            self._en_pessant,
            self._awaiting_promotion_selection,
            self._hash,
        )

    def restore_fields(self, recovery_data, actual_moves): 
        self._color_turn, \
        self._can_white_castle_right, \
        self._can_white_castle_left, \
        self._can_black_castle_right, \
        self._can_black_castle_left, \
        self._state, \
        self._capture_or_move_pawn, \
        self._en_pessant, \
        self._awaiting_promotion_selection, \
        self._hash \
        = deepcopy(recovery_data)
        captured_piece = None
        
        for from_pos, to_pos in actual_moves:
            if to_pos:
                self.set_position(from_pos, self.get_piece(to_pos)) 
                self.set_position(to_pos, None)
            else:
                captured_piece = self._eaten.pop()
        if captured_piece:
            promotion = self.set_position(captured_piece.get_position(), captured_piece) 
            if promotion:
                self._pieces[0 if captured_piece.color == Color.WHITE else 1].remove(promotion)
            self._pieces[0 if captured_piece.color == Color.WHITE else 1].append(captured_piece)
    
    def evaluate(self):
        eval = 0.0
        if self._state == State.BLACK_MATE: 
            return 10000
        if self._state == State.WHITE_MATE: 
            return -10000
        if self._state == State.STALEMATE: 
            return 0
        for piece in self._pieces[0]:
            eval += piece.get_value()
        for piece in self._pieces[1]:
            eval -= piece.get_value()
        return eval
    
    def is_terminal(self):
        return self._state == State.BLACK_MATE or \
            self._state == State.WHITE_MATE or \
            self._state == State.STALEMATE
    
    def is_awaiting_promotion(self):
        return not self._awaiting_promotion_selection is None
    