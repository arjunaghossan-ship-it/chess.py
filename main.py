import pygame
from engine import GameState, Move
from ai import find_best_move
from ai import find_best_move, score_board


BOARD_WIDTH = BOARD_HEIGHT = 512
EVAL_WIDTH = 28                                      # Lebar batang evaluasi
PANEL_WIDTH = 220
WIDTH = BOARD_WIDTH + EVAL_WIDTH + PANEL_WIDTH       # WAJIB dijumlahkan di sini!
HEIGHT = BOARD_HEIGHT
DIMENSION = 8
SQ_SIZE = BOARD_HEIGHT // DIMENSION
MAX_FPS = 60
IMAGES = {}

def draw_eval_bar(screen, gs):
    """Menggambar batang evaluasi vertikal di sebelah kanan papan."""
    bar_x = BOARD_WIDTH
    raw_score = score_board(gs)

    if gs.checkmate:
        white_ratio = 0.0 if gs.white_to_move else 1.0
        eval_text = "M"
    elif gs.stalemate:
        white_ratio = 0.5
        eval_text = "0.0"
    else:
        clamped = max(-1000, min(1000, raw_score))
        white_ratio = 0.5 + (clamped / 2000.0)
        eval_text = f"{abs(raw_score) / 100:.1f}"

    pygame.draw.rect(screen, pygame.Color(30, 30, 30), pygame.Rect(bar_x, 0, EVAL_WIDTH, HEIGHT))
    white_height = int(HEIGHT * white_ratio)
    pygame.draw.rect(
        screen,
        pygame.Color(240, 240, 240),
        pygame.Rect(bar_x, HEIGHT - white_height, EVAL_WIDTH, white_height),
    )

    pygame.draw.line(screen, pygame.Color(150, 150, 150), (bar_x, HEIGHT // 2), (bar_x + EVAL_WIDTH, HEIGHT // 2), 1)

    font = pygame.font.SysFont("Arial", 11, True, False)
    if raw_score >= 0:
        text_surf = font.render(eval_text, True, pygame.Color(20, 20, 20))
        screen.blit(text_surf, (bar_x + (EVAL_WIDTH - text_surf.get_width()) // 2, HEIGHT - 18))
    else:
        text_surf = font.render(eval_text, True, pygame.Color(240, 240, 240))
        screen.blit(text_surf, (bar_x + (EVAL_WIDTH - text_surf.get_width()) // 2, 6))


# PASTIKAN FUNGSI DI BAWAH INI TERPISAH BERSIH:
def draw_move_log(screen, gs):
    panel_x = BOARD_WIDTH + EVAL_WIDTH               # Geser ke kanan melewati eval bar
    panel_rect = pygame.Rect(panel_x, 0, PANEL_WIDTH, HEIGHT)
    pygame.draw.rect(screen, pygame.Color(38, 36, 33), panel_rect)
    # Pastikan screen.blit judul & baris langkah juga memakai panel_x + 15

    pygame.draw.rect(screen, pygame.Color(38, 36, 33), panel_rect)

    font_title = pygame.font.SysFont("Arial", 18, True, False)
    font_moves = pygame.font.SysFont("Consolas", 15, False, False)

    title_surf = font_title.render("Riwayat Langkah", True, pygame.Color("white"))
    screen.blit(title_surf, (panel_x + 15, 12))
    pygame.draw.line(screen, pygame.Color(80, 80, 80), (panel_x + 10, 40), (WIDTH - 10, 40), 1)

    move_lines = []
    for i in range(0, len(gs.move_log), 2):
        turn_num = f"{i // 2 + 1}."
        white_move = gs.move_log[i].get_chess_notation()
        black_move = gs.move_log[i + 1].get_chess_notation() if i + 1 < len(gs.move_log) else ""
        move_lines.append(f"{turn_num:<4} {white_move:<7} {black_move}")

    max_visible_lines = (HEIGHT - 60) // 22
    visible_lines = move_lines[-max_visible_lines:]

    for idx, line in enumerate(visible_lines):
        text_surf = font_moves.render(line, True, pygame.Color(220, 220, 220))
        screen.blit(text_surf, (panel_x + 15, 50 + idx * 22))

def load_images():
    """Memuat gambar bidak satu kali ke dalam memori."""
    pieces = ["wP", "wR", "wN", "wB", "wQ", "wK", "bP", "bR", "bN", "bB", "bQ", "bK"]
    for piece in pieces:
        img = pygame.image.load(f"assets/{piece}.png")
        IMAGES[piece] = pygame.transform.scale(img, (SQ_SIZE, SQ_SIZE))

def draw_board(screen):
    """Menggambar kotak papan 8x8."""
    colors = [pygame.Color(238, 238, 210), pygame.Color(118, 150, 86)]
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[(r + c) % 2]
            pygame.draw.rect(screen, color, pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

def highlight_squares(screen, gs, valid_moves, sq_selected):
    """Memberi warna highlight pada Raja yang skak, petak terpilih, dan tujuan sah."""
    s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)

    # 1. Efek Skak (merah transparan pada Raja yang sedang terancam)
    if gs.in_check():
        king_r, king_c = gs.white_king_location if gs.white_to_move else gs.black_king_location
        s.fill((255, 0, 0, 140))
        screen.blit(s, (king_c * SQ_SIZE, king_r * SQ_SIZE))

    # 2. Highlight petak terpilih (kuning) & tujuan sah (hijau)
    if sq_selected != ():
        r, c = sq_selected
        if gs.board[r][c][0] == ("w" if gs.white_to_move else "b"):
            s.fill((255, 255, 0, 110))
            screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))

            s.fill((0, 255, 0, 100))
            for move in valid_moves:
                if move.start_row == r and move.start_col == c:
                    screen.blit(s, (move.end_col * SQ_SIZE, move.end_row * SQ_SIZE))

def draw_pieces(screen, board):
    """Menggambar bidak berdasarkan matriks 8x8 di GameState."""
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece], pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

def draw_endgame_text(screen, text):
    """Menampilkan teks pengumuman di tengah layar saat game berakhir."""
    font = pygame.font.SysFont("Arial", 32, True, False)
    text_obj = font.render(text, True, pygame.Color("black"))
    text_rect = text_obj.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    pygame.draw.rect(screen, pygame.Color("white"), text_rect.inflate(24, 24))
    pygame.draw.rect(screen, pygame.Color("black"), text_rect.inflate(24, 24), 3)
    screen.blit(text_obj, text_rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Game vs AI")
    clock = pygame.time.Clock()

    gs = GameState()
    load_images()

    valid_moves = gs.get_valid_moves()
    move_made = False
    game_over = False

    sq_selected = ()
    player_clicks = []

    # Pengaturan Pemain: True = Manusia, False = AI
    player_one = True   # Putih = Manusia
    player_two = False  # Hitam = AI

    running = True
    while running:
        human_turn = (gs.white_to_move and player_one) or (not gs.white_to_move and player_two)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Input Klik Mouse (hanya saat giliran manusia & belum game over)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not game_over and human_turn:
                    pos = pygame.mouse.get_pos()
                    col = pos[0] // SQ_SIZE
                    row = pos[1] // SQ_SIZE
                    
                    if col >= 8:
                        continue

                    if sq_selected == (row, col):
                        sq_selected = ()
                        player_clicks = []
                    else:
                        sq_selected = (row, col)
                        player_clicks.append(sq_selected)

                    if len(player_clicks) == 2:
                        move = Move(player_clicks[0], player_clicks[1], gs.board)
                        for i in range(len(valid_moves)):
                            if move == valid_moves[i]:
                                # Pakai valid_moves[i] agar flag Castling & En Passant terbawa
                                gs.make_move(valid_moves[i])
                                move_made = True
                                sq_selected = ()
                                player_clicks = []
                                break
                        if not move_made:
                            player_clicks = [sq_selected]

            # Tombol Pintas Keyboard: Z = Undo, R = Reset Game
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_z:
                    gs.undo_move()
                    # Jika melawan AI, undo 1x lagi agar kembali ke giliran manusia
                    if not (player_one and player_two) and len(gs.move_log) > 0:
                        gs.undo_move()
                    move_made = True
                    game_over = False
                    sq_selected = ()
                    player_clicks = []
                elif event.key == pygame.K_r:
                    gs = GameState()
                    valid_moves = gs.get_valid_moves()
                    sq_selected = ()
                    player_clicks = []
                    move_made = False
                    game_over = False

        # Render papan & langkah pemain dulu sebelum AI berpikir agar layar tidak terasa macet
        draw_board(screen)
        highlight_squares(screen, gs, valid_moves, sq_selected)
        draw_pieces(screen, gs.board)
        
        draw_board(screen)
        highlight_squares(screen, gs, valid_moves, sq_selected)
        draw_pieces(screen, gs.board)
        draw_board(screen)
        highlight_squares(screen, gs, valid_moves, sq_selected)
        draw_pieces(screen, gs.board)
        draw_eval_bar(screen, gs)     # <-- Batang evaluasi di tengah
        draw_move_log(screen, gs)     # <-- Panel notasi di paling kanan
        draw_move_log(screen, gs)  # <-- Tambahkan baris ini


        if gs.checkmate:
            game_over = True
            winner = "Hitam Menang (Skakmat)!" if gs.white_to_move else "Putih Menang (Skakmat)!"
            draw_endgame_text(screen, winner)
        elif gs.stalemate:
            game_over = True
            draw_endgame_text(screen, "Remis (Stalemate)!")

        clock.tick(MAX_FPS)
        pygame.display.flip()

        # Giliran AI berpikir dan melangkah
        if not game_over and not human_turn:
            ai_move = find_best_move(gs, valid_moves)
            if ai_move is None and len(valid_moves) > 0:
                ai_move = valid_moves[0]
            if ai_move is not None:
                gs.make_move(ai_move)
                move_made = True

        # Perbarui daftar langkah legal hanya setelah terjadi langkah baru
        if move_made:
            valid_moves = gs.get_valid_moves()
            move_made = False

    pygame.quit()

if __name__ == "__main__":
    main()
