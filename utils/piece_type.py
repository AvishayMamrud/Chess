class PieceType:
    PAWN = 1 
    ROOK = 2 
    KNIGHT = 3
    BISHOP = 4
    QUEEN = 5
    KING = 6
    
    @classmethod
    def nameof(cls, value):
        for k, v in vars(cls).items():
            if not k.startswith('_') and v == value:
                return k
        return None