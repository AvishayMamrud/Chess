class State:
    REGULAR = 1
    WHITE_IN_CHECK = 2
    BLACK_IN_CHECK = 3
    WHITE_MATE = 4
    BLACK_MATE = 5
    STALEMATE = 6
    # DRAW BY THREEFOLD REPETITION = 7
    # DRAW BY 50 MOVES RULE
    SELECT_PROMOTION = 9
    
    @classmethod
    def nameof(cls, value):
        for k, v in vars(cls).items():
            if not k.startswith('_') and v == value:
                return k
        return None    