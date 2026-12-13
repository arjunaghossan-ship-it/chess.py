import random

# Bobot material standar catur
PIECE_SCORE = {"K": 0, "Q": 900, "R": 500, "B": 330, "N": 320, "P": 100}

# Tabel Posisi (Piece-Square Tables) dari sudut pandang Putih
# Semakin tinggi angkanya, semakin strategis petak tersebut untuk bidak itu
KNIGHT_SCORES = [
    [-50, -40, -30, -30, -30, -30, -40, -50],
    [-40, -20,   0,   0,   0,   0, -20, -40],
    [-30,   0,  10,  15,  15,  10,   0, -30],
    [-30,   5,  15,  20,  20,  15,   5, -30],
    [-30,   0,  15,  20,  20,  15,   0, -30],
    [-30,   5,  10,  15,  15,  10,   5, -30],
    [-40, -20,   0,   5,   5,   0, -20, -40],
    [-50, -40, -30, -30, -30, -30, -40, -50],
]

BISHOP_SCORES = [
    [-20, -10, -10, -10, -10, -10, -10, -20],
    [-10,   0,   0,   0,   0,   0,   0, -10],
    [-10,   0,   5,  10,  10,   5,   0, -10],
    [-10,   5,   5,  10,  10,   5,   5, -10],
    [-10,   0,  10,  10,  10,  10,   0, -10],
    [-10,  10,  10,  10,  10,  10,  10, -10],
    [-10,   5,   0,   0,   0,   0,   5, -10],
    [-20, -10, -10, -10, -10, -10, -10, -20],
]

ROOK_SCORES = [
    [  0,   0,   0,   0,   0,   0,   0,   0],
    [  5,  10,  10,  10,  10,  10,  10,   5],
    [ -5,   0,   0,   0,   0,   0,   0,  -5],
    [ -5,   0,   0,   0,   0,   0,   0,  -5],
    [ -5,   0,   0,   0,   0,   0,   0,  -5],
    [ -5,   0,   0,   0,   0,   0,   0,  -5],
    [ -5,   0,   0,   0,   0,   0,   0,  -5],
    [  0,   0,   0,   5,   5,   0,   0,   0],
]

QUEEN_SCORES = [
    [-20, -10, -10,  -5,  -5, -10, -10, -20],
    [-10,   0,   0,   0,   0,   0,   0, -10],
    [-10,   0,   5,   5,   5,   5,   0, -10],
    [ -5,   0,   5,   5,   5,   5,   0,  -5],
    [  0,   0,   5,   5,   5,   5,   0,  -5],
    [-10,   5,   5,   5,   5,   5,   0, -10],
    [-10,   0,   5,   0,   0,   0,   0, -10],
    [-20, -10, -10,  -5,  -5, -10, -10, -20],
]

PAWN_SCORES = [
    [  0,   0,   0,   0,   0,   0,   0,   0],
    [ 50,  50,  50,  50,  50,  50,  50,  50],
    [ 10,  10,  20,  30,  30,  20,  10,  10],
    [  5,   5,  10,  25,  25,  10,   5,   5],
    [  0,   0,   0,  20,  20,   0,   0,   0],
    [  5,  -5, -10,   0,   0, -10,  -5,   5],
    [  5,  10,  10, -20, -20,  10,  10,   5],
    [  0,   0,   0,   0,   0,   0,   0,   0],
]

PIECE_POSITION_SCORES = {
    "N": KNIGHT_SCORES,
    "B": BISHOP_SCORES,
    "R": ROOK_SCORES,
    "Q": QUEEN_SCORES,
    "P": PAWN_SCORES,
}

CHECKMATE = 100000
STALEMATE = 0
DEPTH = 2  # AI langsung membalas dalam hitungan milidetik


def find_best_move(gs, valid_moves):
    """Fungsi utama yang dipanggil oleh main.py untuk mendapatkan langkah terbaik AI."""
    global next_move
    next_move = None
    random.shuffle(valid_moves)  # Acak urutan awal agar permainan AI bervariasi

    # Move Ordering: dahulukan langkah makan bidak agar Alpha-Beta Pruning jauh lebih cepat
    valid_moves.sort(key=lambda move: move.piece_captured != "--", reverse=True)

    turn_multiplier = 1 if gs.white_to_move else -1
    find_move_negamax_alpha_beta(gs, valid_moves, DEPTH, -CHECKMATE, CHECKMATE, turn_multiplier)
    return next_move


def find_move_negamax_alpha_beta(gs, valid_moves, depth, alpha, beta, turn_multiplier):
    global next_move
    if depth == 0:
        return turn_multiplier * score_board(gs)

    max_score = -CHECKMATE
    for move in valid_moves:
        gs.make_move(move)
        next_moves = gs.get_valid_moves()
        score = -find_move_negamax_alpha_beta(
            gs, next_moves, depth - 1, -beta, -alpha, -turn_multiplier
        )
        gs.undo_move()

        if score > max_score:
            max_score = score
            if depth == DEPTH:
                next_move = move

        alpha = max(alpha, score)
        if alpha >= beta:
            break  # Pangkas cabang yang tidak perlu diperiksa

    return max_score


def score_board(gs):
    """Menilai papan: Positif (+) = Putih unggul, Negatif (-) = Hitam unggul."""
    if gs.checkmate:
        return -CHECKMATE if gs.white_to_move else CHECKMATE
    if gs.stalemate:
        return STALEMATE

    score = 0
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece == "--":
                continue

            # Nilai dasar material + bonus posisi
            piece_type = piece[1]
            pos_score = 0
            if piece_type in PIECE_POSITION_SCORES:
                table = PIECE_POSITION_SCORES[piece_type]
                pos_score = table[r][c] if piece[0] == "w" else table[7 - r][c]

            total_piece_value = PIECE_SCORE[piece_type] + pos_score
            if piece[0] == "w":
                score += total_piece_value
            else:
                score -= total_piece_value

    return score