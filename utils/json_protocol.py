import json
from .constants import *
from core.game import Game, State

class JsonProtocol:
    def __init__(self):
        self.game = Game()
    
    def handle_incoming(self, msg): 
        data = json.loads(msg)
        action = data.get(ACTION)
        resp = dict()
        if action == GET_MOVES_FROM:
            # ACTION: GET_MOVES_FROM, FROM: <position>-> (ACTION: OK, TO: <position>*) | err_msg
            pos = data.get(FROM)
            moves = self.game.get_moves(pos)
            resp[ACTION] = OK
            resp[TO] = moves
        elif action == MOVE_FROM_TO:
            # ACTION: MOVE_FROM_TO, FROM: <position>, TO: <position> -> (ACTION: OK, STATE: <State>) | err_msg
            from_pos = data[FROM]
            to_pos = data [TO]
            moves = self.game.move(from_pos, to_pos)
            resp[ACTION]= OK
            resp[STATE] = self.game.get_state()
            resp[CAN_DRAW] = self.game.can_draw() 
            resp[MOVES] = moves
        elif action == GET_AI_MOVE:
            moves = self.game.get_ai_move()
            resp[ACTION] = OK
            resp[STATE] = self.game.get_state()
            resp[CAN_DRAW] = self.game.can_draw()
            resp[MOVES] = moves
        elif action == RESET_GAME:
            # ACTION: RESET GAME -> ACTION: OK
            if TEXT in data:
                gameLayout = data[TEXT]
                self.game.new_game(gameLayout)
            else:
                self.game.new_game()
            resp[ACTION] = OK
        elif action == UNDO:
            self.game.move_randomly()
        elif action == REDO:
            resp[ACTION] = ERROR
            resp[TEXT] = "unsupported action"
        elif action == PROMOTE:
            piece_type_to_promote = data.get(PIECE_TYPE)
            moves = self.game.promote(piece_type_to_promote)
            resp[ACTION] = OK
            resp[STATE] = self.game.get_state() 
            # resp [MOVES] = moves
        else:
            raise Exception("")
        return json.dumps(resp)
    
    def errmsg(self):
        return json.dumps({ACTION: ERROR, TEXT: "invalid_json"})