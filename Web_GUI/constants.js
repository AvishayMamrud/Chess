const Actions = Object.freeze({
    GET_MOVES_FROM: "GET_MOVES_FROM",
    MOVE_FROM_TO: "MOVE_FROM_TO",
    GET_AI_MOVE: "GET_AI_MOVE",
    RESET_GAME: "RESET_GAME",
    UNDO: "UNDO",
    REDO: "REDO",
    OK: "OK",
    ERROR: "ERROR",
    PROMOTE: "PROMOTE",
});

const Fields = Object.freeze({
    ACTION: "ACTION",
    TEXT: "TEXT",
    FROM: "FROM",
    TO: "TO",
    STATE: "STATE",
    PIECE_TYPE: "PIECE_TYPE",
    CAN_DRAW: "CAN_DRAW",
    MOVES: "MOVES",
});

const PieceTypes = Object.freeze({
    PAWN: 1,
    ROOK: 2,
    KNIGHT: 3,
    BISHOP: 4,
    QUEEN: 5,
    KING: 6
});

const States = Object.freeze({
    REGULAR: 1,
    WHITE_IN_CHECK: 2,
    BLACK_IN_CHECK: 3,
    WHITE_MATE: 4,
    BLACK_MATE: 5,
    STALEMATE: 6,
    SELECT_PROMOTION: 9,
});

const Colors = Object.freeze({
    WHITE: 1,
    BLACK: 2
});

export { Actions, Fields, PieceTypes, States, Colors };