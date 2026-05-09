import { Protocol } from "./protocol.js";
import { PieceTypes, States, Colors } from "./constants.js";

const CLS_HIGHLIGHT0 = 'highlight0';
const CLS_HIGHLIGHT1 = 'highlight1';
const CLS_HIGHLIGHT2 = 'highlight2';
const CLS_PIECE = 'piece';
const CLS_SQUARE = 'square';
const CLS_BACKPLATE = 'backplate';
const CLS_POPUP_TEXT = 'popup_text';
const MESSAGE_BOARD = 'messageBoard';
const POPUP_ID = 'popup';

const svgNS = 'http://www.w3.org/2000/svg';

const rows = 8;
const cols = 8;
const boardSize = 640;
const squareSize = boardSize / cols;

let selected = null;
let markedPositions = [];
let lastMovePositions = [];
let captured = [];
let gameOn = false;
let canDraw = false;
let colorTurn = null;
let protocol = new Protocol();
let lowerColor = Colors.BLACK;

const tasks = [];
let isProcessing = false;

async function resetGame() {
	const gameLayout = "RNBQKBNR/PPPPPPPP/8/8/8/8/pppppppp/rnbqkbnr w KQkq - 0 1";
    await protocol.newGame(gameLayout);
    const container = document.getElementById('boardContainer');
    container.innerHTML = "";
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('width', boardSize);
    svg.setAttribute('height', boardSize);
    svg.setAttribute('viewBox', `0 0 ${boardSize} ${boardSize}`);
    svg.id = 'boardSVG';

    for (let y = 0; y < rows; y++) {
        for (let x = cols - 1; x >= 0; x--) {
            const rect = document.createElementNS(svgNS, 'rect');
            rect.setAttribute('width', squareSize);
            rect.setAttribute('height', squareSize);

            const isLight = ((x + y) % 2 === 0);
            rect.setAttribute('fill',
                isLight ? getComputedStyle(document.documentElement).getPropertyValue('--light') :
                    getComputedStyle(document.documentElement).getPropertyValue('--dark'));
            rect.addEventListener('click', addTaskOnClick);

            const g = document.createElementNS(svgNS, 'g');
            g.id = `g_${y}_${x}`;
            g.classList.add(CLS_SQUARE);
            g.setAttribute("transform", `translate(${x * squareSize}, ${y * squareSize})`);
            g.dataset.y = y;
            g.dataset.x = x;

            g.appendChild(rect);
            svg.appendChild(g);
        }
    }

    const pieceGroup = document.createElementNS(svgNS, 'g');
    pieceGroup.id = 'pieces';
    svg.appendChild(pieceGroup);
    container.appendChild(svg);

	arrangePiecesByStateString(gameLayout);
	gameOn = true;
	colorTurn = Colors.WHITE;
	const claimDrawBtn = document.getElementById("claimDrawBtn");
	claimDrawBtn.disabled = true;
	lowerColor = Colors.BLACK;
	offerColorOptions();
}

function switchSides() {
	for (let y = 0; y < rows; y++) {
		for (let x = 0; x < cols; x++) {
			const g1 = document.getElementById(`g_${y}_${x}`);
			if (lowerColor === Colors.BLACK) {
				const new_x = cols - g1.dataset.x	-1;
				const new_y = rows - g1.dataset.y - 1;
				g1.setAttribute("transform", `translate(${new_x * squareSize}, ${new_y * squareSize})`);
			}else{
				const new_x = g1.dataset.x;
				const new_y = g1.dataset.y;
				g1.setAttribute("transform", `translate(${new_x * squareSize} , ${new_y * squareSize})`);
			}
		}
	}
	lowerColor = lowerColor == Colors.WHITE ? Colors.BLACK : Colors.WHITE;
}

function createPiece(ptype, color) {
	const piece = document.createElementNS(svgNS, 'text'); 
	piece.setAttribute('width', squareSize); 
	piece.setAttribute('height', squareSize); 
	piece.setAttribute('x', squareSize / 2); 
	piece.setAttribute('y', squareSize / 2); 
	piece.classList.add('piece');
	piece.classList.add(getColorString(color)); 
	piece.addEventListener('click', addTaskOnClick);
	const ch = getCharByPieceTypeAndColor(ptype, color); 
	piece.textContent = ch;
	piece.dataset.ptype = ptype; 
	piece.dataset.color = color; 
	return piece;
}

function offerPromotionOptions(y, x){
	displayMessage("Select a piece to promote the pawn"); 
	const popup = document.createElementNS(svgNS, 'g'); 
	popup.id = POPUP_ID;
	const backplate = document.createElementNS(svgNS, 'rect'); 
	backplate.setAttribute('width', 6 * squareSize);
	backplate.setAttribute('height', 2 * squareSize);
	backplate.classList.add(CLS_BACKPLATE);
	popup.appendChild(backplate);
	const spacing = 6 * squareSize / 13;
	const starty = 3 * squareSize;
	const texto = document.createElementNS(svgNS, 'text'); 
	texto.setAttribute('x', 3 * squareSize);
	texto.setAttribute('y', 0.5 * squareSize);
	texto.classList.add(CLS_POPUP_TEXT);
	texto.textContent = "Select a piece to promote the pawn: "; 
	popup.appendChild(texto);
	let i = 0;
	for (let ptype of [PieceTypes.QUEEN, PieceTypes.ROOK, PieceTypes.KNIGHT, PieceTypes.BISHOP]){
		const piece = createPiece(ptype, colorTurn);
		piece.setAttribute('x',(3 * i + 1) * spacing + squareSize / 2);
		piece.setAttribute('y', 1.3 * squareSize); 
		// piece.setAttribute('width', squareSize);
		piece.removeEventListener('click', addTaskOnClick);
		piece.addEventListener('click', () => promote(ptype, colorTurn, y, x));
		popup.appendChild(piece);
		i++;
	}
	popup.setAttribute("transform", `translate(${squareSize}, ${starty})`);
	const svg = document.getElementById('boardSVG'); svg.appendChild(popup);
}

function offerColorOptions(y, x) {
	displayMessage("Select a color");
	const popup = document.createElementNS(svgNS, 'g'); 
	popup.id = POPUP_ID;
	const backplate = document.createElementNS(svgNS, 'rect');
	backplate.setAttribute('width', 6 * squareSize); 
	backplate.setAttribute('height', 2 * squareSize); 
	backplate.classList.add(CLS_BACKPLATE); 
	popup.appendChild(backplate);
	const spacing = 6 * squareSize / 18;
	const starty = 3 * squareSize;
	const texto = document.createElementNS(svgNS, 'text'); 
	texto.setAttribute('x', 3 * squareSize); 
	texto.setAttribute('y', 0.5 * squareSize); 
	texto.classList.add(CLS_POPUP_TEXT);
	texto.textContent = "Which color would you like to play?";
	popup.appendChild(texto);
	const blackKing = createPiece(PieceTypes.KING, Colors.BLACK); 
	blackKing.setAttribute('x', 4.5 * spacing + squareSize / 2); 
	blackKing.setAttribute('y', 1.3 * squareSize);
	blackKing.removeEventListener('click', addTaskOnClick);
	blackKing.addEventListener('click', async () => selectColor(Colors.BLACK)); 
	const whiteKing = createPiece(PieceTypes.KING, Colors.WHITE); 
	whiteKing.setAttribute('x', 10.5 * spacing + squareSize / 2); 
	whiteKing.setAttribute('y', 1.3 * squareSize);
	whiteKing.removeEventListener('click', addTaskOnClick);
	whiteKing.addEventListener('click', async () => selectColor(Colors.WHITE));
	popup.appendChild(blackKing);
	popup.appendChild(whiteKing);
	popup.setAttribute("transform", `translate(${squareSize}, ${starty})`);
	const svg = document.getElementById('boardSVG');
	svg.appendChild(popup);
}

async function selectColor(color) {
	colorTurn = Colors.WHITE;
	if (lowerColor != color) {
		switchSides();
	}
	
	if (color != Colors.WHITE) {
		await protocol.askForAIMove();
	}else{
		displayMessage("WHITE's turn");
	}
	
	const popup = document.getElementById(POPUP_ID);
	if (popup.parentNode) popup.parentNode.removeChild(popup);

	console.log(`game is on - ${gameOn}`);
}

async function addTaskOnClick(e) {
	await addTask(async () => await onSquareClick(e));
}

async function onSquareClick(e) {
	console.log(`onSquareClick - ${gameOn}`);
	if (!gameOn) return;
	
	const g = e.target.closest(`.${CLS_SQUARE}`);
	if(!g) return;
	const y = Number(g.dataset.y);
	const x = Number(g.dataset.x);
	const piece = g.querySelector(`.${CLS_PIECE}`); 
	const highlight =g.querySelector(`.${CLS_HIGHLIGHT1}`);
	console.log(`piece - ${piece}. selected - ${selected}. highlight - ${highlight}`);
	if (piece !== null) {
		await onPieceClicked(piece, y, x, highlight !== null);
	}else if (selected !== null && highlight != null){
		await protocol.move(selected, [y, x]);
	}else{
		displayMessage("Illegal move");
	}
}

async function onPieceClicked(piece, y, x, isHighlighted) { 
	const color = piece.dataset.color;
	console.log(`onPieceClicked - ${color == colorTurn}`);
	clearLastMoveMark();
	if (selected !== null && color != colorTurn) {
		if (isHighlighted) {
			await protocol.move(selected, [y, x]);
		}else{
			secondaryMsg("Illegal move");
		}
	}else if (color == colorTurn) {
		clearPotentialMoves();
		selected = [y, x];
		const moves = await protocol.getMoves(y, x); 
		markPotentialMoves([y, x], moves);
	}else{
		secondaryMsg("Illegal move");
	}
}

function markPotentialMoves(currPosition, positions) {
	const g= document.getElementById(`g_${currPosition[0]}_${currPosition[1]}`); 
	const rect = document.createElementNS(svgNS, 'rect');
	rect.setAttribute('width', squareSize); 
	rect.setAttribute('height', squareSize); 
	rect.classList.add(CLS_HIGHLIGHT0);
	rect.addEventListener('click', addTaskOnClick);
	g.appendChild(rect);
	markedPositions.push(rect);
	positions.forEach(m => {
		const g = document.getElementById(`g_${m[0]}_${m[1]}`); 
		const rect = document.createElementNS(svgNS, 'rect'); 
		rect.setAttribute('width', squareSize); 
		rect.setAttribute('height', squareSize);
		rect.classList.add(CLS_HIGHLIGHT1); 
		rect.addEventListener('click', addTaskOnClick);
		g.appendChild(rect);
		markedPositions.push(rect);
	})
}

function markLastMove(position) {
	const g = document.getElementById(`g_${position[0]}_${position[1]}`); 
	const rect = document.createElementNS(svgNS, 'rect');
	rect.setAttribute('width', squareSize);
	rect.setAttribute('height', squareSize);
	rect.classList.add(CLS_HIGHLIGHT2);
	rect.addEventListener('click', addTaskOnClick);
	g.appendChild(rect);
	lastMovePositions.push(rect);
}
	
function clearPotentialMoves() {
	markedPositions.forEach(h => {
		if (h.parentNode) h.parentNode.removeChild(h);
	})
	markedPositions = [];
}

function clearLastMoveMark() {
	lastMovePositions.forEach(h => {
		if (h.parentNode) h.parentNode.removeChild(h);
	});
	lastMovePositions = [];
}

function toggleColorTurn() { 
	if(colorTurn == Colors.WHITE) {
		colorTurn = Colors.BLACK;
	}else{
		colorTurn = Colors.WHITE;
	}
	displayMessage(`${getColorString(colorTurn)}'s turn`);
}

function offerDraw(canDraw) {
	const claimDrawBtn = document.getElementById("claimDrawBtn"); 
	claimDrawBtn.disabled = !canDraw;
}

function claimDraw() {
	gameOn = false;
	const claimDrawBtn = document.getElementById("claimDrawBtn"); 
	claimDrawBtn.disabled = true;
	displayMessage("Game finished with a draw");
}

async function promote(ptype, color, row, col) {
	log(`promoting ${getCharByPieceTypeAndColor(ptype, color)} (${row}, ${col})`); 
	const g = document.getElementById(`g_${row}_${col}`);
	if(!g) return;
	const y = Number(g.dataset.y);
	const x = Number(g.dataset.x);
	const piece = g.querySelector(`.${CLS_PIECE}`);
	if (!piece) return;
	g.removeChild(piece);
	const newPiece = createPiece(ptype, color); 
	g.appendChild(newPiece);
	const popup = document.getElementById(POPUP_ID);
	if (popup.parentNode) popup.parentNode.removeChild(popup);
	await protocol.PromotePawn(ptype);
}

function displayMessage(msg, warnning = false, large = false) { 
	const messageBoard = document.getElementById(MESSAGE_BOARD); 
	messageBoard.textContent = msg;
}

function handleGameState(currState, row, col) {
	if (currState == States.WHITE_IN_CHECK) {
		gameOn = true;
		displayMessage("WHITE in check!!!");
	}else if (currState == States.BLACK_IN_CHECK) { 
		gameOn = true;
		displayMessage("BLACK in check!!!");
	}else if (currState == States.WHITE_MATE) {
		gameOn = false;
		displayMessage("BLACK has won!!!"); 
		gameOver()
	}else if (currState == States.BLACK_MATE) {
		gameOn = false;
		displayMessage("WHITE has won!!!");
		gameOver();
	}else if (currState == States.STALEMATE) {
		gameOn = false;
		displayMessage("It is a stand still."); 
	}else if (currState == States.SELECT_PROMOTION) {
		gameOn = false;
		offerPromotionOptions(row, col);
	}else{
		gameOn = true;
	}
	
	if(gameOn && currState != States.SELECT_PROMOTION) { 
		toggleColorTurn();
	}
}

function gameOver() {
	const svg = document.getElementById('boardSVG')
	// const container = document.getElementById('boardContainer');
	// container.classList.add("just_move_animation")
	svg.classList.add("rotate_animation");
}

function handleMove(move, markMove = false) {
	var rowFrom, colFrom;
	if (Array.isArray(move[0])) {
		rowFrom = move[0][0];
		colFrom = move[0][1];
	}

	if (move[1] == null) {
		const g= document.getElementById(`g_${rowFrom}_${colFrom}`); 
		const capturedPiece = g.querySelector(`.${CLS_PIECE}`);
		g.removeChild(capturedPiece); 
		captured.push(capturedPiece);
	}else{
		const rowTo = move[1][0]; 
		const colTo = move[1][1];
		if (!Array.isArray(move[0])) {
			const piece = createPiece(move[0], colorTurn); 
			g.appendChild(piece);
		}else{
			log(`${getColorString(colorTurn)}'S MOVE - [${move[0]}] -> [${move[1]}]`);
			const g1 = document.getElementById(`g_${rowFrom}_${colFrom}`); 
			const g2= document.getElementById(`g_${rowTo}_${colTo}`); 
			const movedPiece = g1.querySelector(`.${CLS_PIECE}`);
			g1.removeChild(movedPiece);
			g2.appendChild(movedPiece);
			if (markMove) {
				markLastMove(move[0]);
				markLastMove(move[1]);
			}
		}
	}
}

function secondaryMsg(msg) {
	return;
}

function arrangePiecesByStateString(stateStr) {
	let i = 0;
	let currSQ = +0;
	while (i < stateStr.length && currSQ < 64){

		const y = Math.floor(currSQ / rows); 
		const x = currSQ % cols;
		const ch = stateStr[i];
		if (ch == '/'){
			i++;
			continue;
		}else if (ch >= '1' && ch <= '8') {
			currSQ += Number(stateStr[i++]);
		}else{
			const ptype = getPieceTypeByChar(ch);
			const color = ch <= 'Z' ? Colors.WHITE : Colors.BLACK; 
			const piece = createPiece(ptype, color);
			const g= document.getElementById(`g_${y}_${x}`); 
			g.appendChild(piece);
			currSQ++;
			i++;
		}
	}
}

function getPieceTypeByChar(ch) { 
	return {
		p: PieceTypes.PAWN, 
		r: PieceTypes.ROOK, 
		n: PieceTypes.KNIGHT,
		b: PieceTypes.BISHOP,
		q: PieceTypes.QUEEN, 
		k: PieceTypes.KING
	}[ch.toLowerCase()];
}

function getCharByPieceTypeAndColor(ptype, color) {
	return {
		[`${PieceTypes.PAWN} ${Colors.WHITE}`]: '\u2659',
		[`${PieceTypes.ROOK} ${Colors.WHITE}`]: '\u2656',
		[`${PieceTypes.KNIGHT} ${Colors.WHITE}`]: '\u2658',
		[`${PieceTypes.BISHOP} ${Colors.WHITE}`]: '\u2657',
		[`${PieceTypes.QUEEN} ${Colors.WHITE}`]: '\u2655',
		[`${PieceTypes.KING} ${Colors.WHITE}`]: '\u2654',
		[`${PieceTypes.PAWN} ${Colors.BLACK}`]: '\u265F',
		[`${PieceTypes.ROOK} ${Colors.BLACK}`]: '\u265C',
		[`${PieceTypes.KNIGHT} ${Colors.BLACK}`]: '\u265E',
		[`${PieceTypes.BISHOP} ${Colors.BLACK}`]: '\u265D',
		[`${PieceTypes.QUEEN} ${Colors.BLACK}`]: '\u265B',
		[`${PieceTypes.KING} ${Colors.BLACK}`]: '\u265A'
	}[`${ptype} ${color}`];
}

function getColorString(color) {
	if (color == Colors.BLACK) return "BLACK";
	else return "WHITE";
}

function log(msg) {
	const d = document.getElementById('log');
	d.innerText = msg + "\n" + d.innerText;
}

async function addTask(task) {
	tasks.push(task);
	if (!isProcessing) await processTasks();
}

async function processTasks() {
	isProcessing = true;
	while (tasks.length > 0) {
		const task = tasks.shift(); 
		await task();
	}
	isProcessing = false;
}

await resetGame();
window.resetGame = resetGame;
window.switchSides = switchSides;
window.canDraw = canDraw;
export { log, displayMessage, handleMove, handleGameState, clearPotentialMoves, toggleColorTurn, offerDraw };