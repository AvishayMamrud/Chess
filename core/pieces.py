from utils.color import Color
from utils.state import State

class Piece(object):
    def __init__(self, color, position):
        self.color = color
        self.direction = 1 if self.color == Color.WHITE else -1
        self.position= tuple(position)
    
    def set_position(self, position):
        if 0 > position[0] or position[0] >= 8 or 0 > position[1] or position[1] >= 8: 
            raise Exception(self.__repr__() + "set to pos " + str(position) + ".illegal position!!")
        self.position = tuple(position)
    
    def get_position(self):
        return self.position
    
    def get_moves(self, board):
        raise NotImplementedError()
    
    def after_move(self, board, from_pos, to_pos): 
        raise NotImplementedError()
    
    def can_attack(self, pos):
        raise NotImplementedError()
    
    def get_value(self):
        raise NotImplementedError()
    
    def is_pawn(self):
        return False

    def handle_rook_capture(self, board, to_pos): 
        if to_pos[0] % 7 + to_pos[1] % 7 == 0: 
            to_pos[0] == 7 and((to_pos[1] == 7 and board.set_can_black_castle_right()) or (to_pos[1] == 0 and board.set_can_black_castle_left()))
            to_pos[0] == 0 and((to_pos[1] == 7 and board.set_can_white_castle_right()) or (to_pos[1] == 0 and board.set_can_white_castle_left()))


class Rook(Piece):
    def get_moves(self, board):
        x, y = self.position
        directions =(
           (0,1),
           (1,0),
           (0,-1),
           (-1,0)
        )
        silent_moves = []
        capture_moves = []
        for dx, dy in directions:
            step = 1
            move = (x + dx * step, y + dy * step)
            while 0 <= move[0] < 8 and 0 <= move[1] < 8:
                pc = board.get_piece(move)
                if pc:
                    if pc.color != self.color:
                        capture_moves.append(move)
                    break
                else:
                    silent_moves.append(move)
                step += 1
                move = (x + dx * step, y + dy * step)
        return capture_moves, silent_moves

    def __str__(self):
        return 'R' if self.color == Color.WHITE else 'r'
    
    def __repr__(self):
        return "A %s Rook located at %s" % (str(self.color), str(self.position))
    
    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        board.increase_capture_or_move_pawn()
        if self.color == Color.WHITE:
            if tuple(from_pos) == (0, 7):
                board.set_can_white_castle_right()
            elif tuple(from_pos) == (0, 0):
                board.set_can_white_castle_left()
        
        else:
            if tuple(from_pos) == (7, 7):
                board.set_can_black_castle_right()
            elif tuple(from_pos) == (7, 0): 
                board.set_can_black_castle_left()
        board.toggle_color_turn()
        return [[from_pos, to_pos]]

    def can_attack(self, pos):
        return pos[0] == self.position[0] or pos[1] == self.position[1]
    
    def get_value(self):
        return 5

class Knight(Piece):
    def get_moves(self, board):
        x, y = self.position
        silent_moves = []
        capture_moves = []
        moves = [
           (x + 1, y + 2),
           (x - 1, y + 2),
           (x + 1, y - 2),
           (x - 1, y - 2),
           (x + 2, y + 1),
           (x - 2, y + 1),
           (x + 2, y - 1),
           (x - 2, y - 1),
        ]
        for move in moves:
            if board.is_legal(move):
                pc = board.get_piece(move)
                if not pc:
                    silent_moves.append(move)
                elif pc.color != self.color:
                    capture_moves.append(move)
        return capture_moves, silent_moves
    
    def __str__(self):
        return 'N' if self.color == Color.WHITE else 'n'
    
    def __repr__(self):
        return "A %s Knight located at %s" % (str(self.color), str(self.position))

    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        self.handle_rook_capture(board, to_pos)
        board.increase_capture_or_move_pawn()
        board.toggle_color_turn()
        return [[from_pos, to_pos]]
    
    def can_attack(self, pos): 
        y1, x1 = pos
        y2, x2 = self.position
        dy = abs(y1 - y2)
        dx = abs(x1 - x2) 
        return dy + dx == 3 and abs(dy - dx) == 1
    
    def get_value(self): 
        return 3

class Bishop(Piece):
    def get_moves(self, board): 
        y, x = self.position
        silent_moves = []
        capture_moves = []
        for i in range(-1, 2, 2):
            for j in range(-1, 2, 2):
                step = 1
                move =(y + i * step, x + j * step) 
                while board.is_legal(move): 
                    pc = board.get_piece(move) 
                    if pc:
                        if pc.color != self.color:
                            capture_moves.append(move)
                        break
                    else:
                        silent_moves.append(move)
                    step += 1
                    move = (y + i * step, x + j * step)
        return capture_moves, silent_moves
    
    def __str__(self):
        return 'B' if self.color == Color.WHITE else 'b'
    
    def __repr__(self):
        return "A %s Bishop located at %s" % (str(self.color), str(self.position))
    
    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        self.handle_rook_capture(board, to_pos) 
        board.increase_capture_or_move_pawn() 
        board.toggle_color_turn()
        return [[from_pos, to_pos]]
    
    def can_attack(self, pos): 
        y1, x1 = pos
        y2, x2 = self.position
        dy = abs(y1 - y2)
        dx = abs(x1 - x2)
        return dy == dx
    
    def get_value(self):
        return 3
        
class Queen(Piece):
    def get_moves(self, board):
        x, y = self.position
        silent_moves = []
        capture_moves = []
        for i in range(-1, 2, 1):
            for j in range(-1, 2, 1):
                step = 1
                move = (x + i * step, y + j * step)
                while 0 <= move[0] < 8 and 0 <= move[1] < 8: 
                    pc = board.get_piece(move)
                    if pc:
                        if pc.color != self.color:
                            capture_moves.append(move)
                        break
                    else:
                        silent_moves.append(move)
                    step += 1
                    move = (x + i * step, y + j * step)
        return capture_moves, silent_moves
    
    def __str__(self):
        return 'Q' if self.color == Color.WHITE else 'q'
    
    def __repr__(self):
        return "A %s Queen located at %s" % (str(self.color), str(self.position))

    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        self.handle_rook_capture(board, to_pos)
        board.increase_capture_or_move_pawn()
        board.toggle_color_turn()
        return [[from_pos, to_pos]]
    
    def can_attack(self, pos):
        y1, x1 = pos
        y2, x2 = self.position
        dy = abs(y1 - y2)
        dx = abs(x1 - x2)        
        return dy == dx or y1 == y2 or x1 == x2
    
    def get_value(self):
        return 9
    
class King(Piece):
    def get_moves(self, board):
        y, x = self.position
        silent_moves = []
        capture_moves = []
        
        moves = [
           (y + 1, x),
           (y - 1, x),
           (y + 1, x + 1),
           (y - 1, x + 1),
           (y + 1, x - 1),
           (y - 1, x - 1),
           (y, x + 1),
           (y, x - 1),
        ]

        if  board.get_state() == State.REGULAR and \
            board.can_castle_right() and \
            all([board.get_piece((y, x + px)) is None for px in(1, 2)]) and \
            not any([board.is_under_threat(self.color,(y, x + px)) for px in(0, 1, 2)]):
            silent_moves.append((y, x + 2))
        if  board.get_state() == State.REGULAR and \
            board.can_castle_left() and \
            all([board.get_piece((y, x + px)) is None for px in(-1, -2)]) and \
            not any([board.is_under_threat(self.color,(y, x + px)) for px in(0, -1, -2)]):
            silent_moves.append((y, x - 2))
        for move in moves:
            if board.is_legal(move):
                pc = board.get_piece(move)
                if not pc:
                    silent_moves.append(move)
                elif pc.color != self.color:
                    capture_moves.append(move)
        return capture_moves, silent_moves
    
    def __str__(self):
        return 'K' if self.color == Color.WHITE else 'k'
    
    def __repr__(self):
        return "A %s King located at %s"(str(self.color), str(self.position)) 
    
    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        self.handle_rook_capture(board, to_pos)
        moves = [[from_pos, to_pos]]
        if self.color == Color.WHITE:
            board.set_can_white_castle_right()
            board.set_can_white_castle_left()
        else:
            board.set_can_black_castle_right() 
            board.set_can_black_castle_left()
        if to_pos[1] - from_pos[1] > 1:
            rook_moves = board.move((from_pos[0], 7), (from_pos[0], 5)) 
            moves.extend(rook_moves)
        elif to_pos[1] - from_pos[1] < -1:
            rook_moves = board.move((from_pos[0], 0), (from_pos[0], 3))
            moves.extend(rook_moves)
        else:
            board.increase_capture_or_move_pawn()
            board.toggle_color_turn()
        return moves

    def can_attack(self, pos):
        y1, x1 = pos
        y2, x2 = self.position
        dy = abs(y1 - y2)
        dx = abs(x1 - x2)
        return dy <= 1 and dx <= 1
    
    def get_value(self):
        return 0

class Pawn(Piece):
    def get_moves(self, board): 
        y, x = self.position
        silent_moves = []
        capture_moves = []
        forward = (y + self.direction, x)
        if 0 <= forward[0] < 8:
            if board.get_piece(forward) is None:
                silent_moves.append(forward)
                forward = (y + self.direction * 2, x) 
                if (y - self.direction) % 7 == 0 and board.get_piece(forward) is None:
                    silent_moves.append(forward) 
            diagonal1 = (y + self.direction, x + 1) 
            diagonal2 = (y + self.direction, x - 1)
            pc1 = board.is_legal(diagonal1) and board.get_piece(diagonal1)
            pc2 = board.is_legal(diagonal2) and board.get_piece(diagonal2)
        
            if(pc1 and pc1.color != self.color) or (board.is_en_pessant(diagonal1, self.color)):
                capture_moves.append(diagonal1)
            if(pc2 and pc2.color != self.color) or (board.is_en_pessant(diagonal2, self.color)):
                capture_moves.append(diagonal2)

        return capture_moves, silent_moves
    
    def __str__(self):
        return 'p' if self.color == Color.WHITE else 'p'
    
    def __repr__(self):
        return "A %s Pawn located at %s" %(str(self.color), str(self.position))
    
    def after_move(self, board, from_pos, to_pos):
        self.set_position(to_pos)
        self.handle_rook_capture(board, to_pos)
        board.reset_capture_or_move_pawn()
        if(self.color == Color.WHITE and to_pos[0] == 7) or (self.color == Color.BLACK and to_pos[0] == 0): 
            board.set_await_promotion(to_pos)
        else:
            board.toggle_color_turn()
            if abs(from_pos[0] - to_pos[0]) > 1:
                board.set_en_pessant(from_pos[1])
        return [[from_pos, to_pos]]
    
    def can_attack(self, pos):
        y1, x1 = pos
        y2, x2 = self.position
        return y1 == y2 + self.direction and abs(x1 - x2) == 1

    def get_value(self):
        return 1

    def is_pawn(self):
        return True
