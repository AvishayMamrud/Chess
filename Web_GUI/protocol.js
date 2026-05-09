import { Actions, Fields, States } from "./constants.js"
import { log, displayMessage, handleMove, handleGameState, clearPotentialMoves, toggleColorTurn, offerDraw } from "./script.js"

const PORT = 8000;
const API_BASE = "127.0.0.1";

class Protocol {
	constructor() {
		this.tasks = []
		this.isProcessing = false
	}

	addTask(task) {
		this.tasks.push(task)
		if(!isProcessing) processTasks();
	}

	processTasks() {
		this.isProcessing = true;
		while(this.tasks.length > 0) {
			const task= this.tasks.shift();
			task();
		}
		this.isProcessing = false;
	}

	async getMoves(row, col) { 
		const msg = {}
		msg[Fields.ACTION] = Actions.GET_MOVES_FROM; 
		msg[Fields.FROM] = [row, col];
		const obj = await this.sendAndReceive(msg);
		if (obj[Fields.ACTION] == Actions.ERROR) { 
			displayMessage(obj[Fields.TEXT]);
			return [];
		}else{
			return Object.values(obj[Fields.TO]);
		}
	}

	async move(fromPos, toPos) {
		const rowFrom = fromPos[0];
		const colFrom = fromPos [1];
		const rowTo = toPos[0];
		const colTo = toPos[1];
		const msg = {}
		msg[Fields.ACTION] = Actions.MOVE_FROM_TO; 
		msg[Fields.FROM] = [rowFrom, colFrom];
		msg[Fields.TO] = [rowTo, colTo];
		const obj = await this.sendAndReceive(msg); 
		const currState = obj[Fields.STATE];
		const moves = obj[Fields.MOVES];
		const canDraw = obj[Fields.CAN_DRAW]; 
		if (currState === 0 || moves == null) {
			return;
		}
		clearPotentialMoves();
		for (var mov of moves) {
			handleMove(mov, false);
		}
		handleGameState(currState, rowTo, colTo); 
		offerDraw(canDraw);
		if ([
			States.REGULAR,
			States.WHITE_IN_CHECK,
			States.BLACK_IN_CHECK
		].includes(currState)) {
			await this.askForAIMove();
		}
	}

	async newGame(gameLayout) {
		const msg = {};
		msg[Fields.ACTION] = Actions.RESET_GAME;
		msg[Fields.TEXT] = gameLayout;
		const obj = await this.sendAndReceive(msg);
		if (obj[Fields.ACTION] == Actions.ERROR) displayMessage(obj[Fields.TEXT]);
	}

	async PromotePawn(ptype) {
		const msg = {};
		msg[Fields.ACTION] = Actions.PROMOTE;
		msg[Fields.PIECE_TYPE] = ptype;
		const obj = await this.sendAndReceive(msg)
		const currState = obj[Fields.STATE]
		const canDraw = obj[Fields.CAN_DRAW];
		handleGameState(currState, -1, -1);
		offerDraw(canDraw);
		if([
			States.REGULAR,
			States.WHITE_IN_CHECK,
			States.BLACK_IN_CHECK
		].includes(currState)){
			await this.askForAIMove();
		}
	}

	async askForAIMove() {
		const msg = {};
		msg[Fields.ACTION] = Actions.GET_AI_MOVE; 
		const obj = await this.sendAndReceive(msg);
		const currState = obj[Fields.STATE];
		const steps = obj[Fields.MOVES];
		const canDraw = obj[Fields.CAN_DRAW];
		if (currState == 0 || steps == null) return;
		clearPotentialMoves();
		for (var mov of steps) { 
			handleMove(mov, true);
		}

		let row = -1;
		let col = -1;
		for (var step of steps) {
			if (step[1] !== null) {
				row = step[1][0]
				col = step[1][1]
			}
		}

		handleGameState(currState, row, col);
		offerDraw(canDraw);
	}

	// cskj(){
	// for (var i 1; i <= 7; i++) {
	//     askForAIMove()
	// }

	async sendAndReceive(msg) {
		log(`Sending: ${JSON.stringify(msg)}`) 
		const resp = await fetch(API_BASE, {
			method: 'POST',
			headers: {'Content-Type': 'application/json'}, 
			body: JSON.stringify(msg)
		});
		const res = await resp.json();
		log(`Received: ${res}`)
		return JSON.parse(res);
	}
}

export { Protocol };