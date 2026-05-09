class Color:
    WHITE = 1
    BLACK = 2

    @classmethod
    def nameof(cls, value):
        for k, v in vars(cls).items():
            if not k.startswith('_') and v == value:
                return k
        return None