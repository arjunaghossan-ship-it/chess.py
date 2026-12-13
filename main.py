import pygame
from engine import GameState, Move

# 1. Konfigurasi Layar & Ukuran Petak
WIDTH = HEIGHT = 512
DIMENSION = 8
SQ_SIZE = WIDTH // DIMENSION
MAX_FPS = 60
IMAGES = {}

def load_images():
    """Memuat gambar bidak satu kali ke dalam memori."""
    pieces = ["wP", "wR", "wN", "wB", "wQ", "wK", "bP", "bR", "bN", "bB", "bQ", "bK"]
    for piece in pieces:
        img = pygame.image.load(f"assets/{piece}.png")
        IMAGES[piece] = pygame.transform.scale(img, (SQ_SIZE, SQ_SIZE))

def draw_board(screen):
    """Menggambar kotak papan 8x8."""
    colors = [pygame.Color(238, 238, 210), pygame.Color(118, 150, 86)]  # Krem & Hijau klasik
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[(r + c) % 2]
            pygame.draw.rect(screen, color, pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

def draw_pieces(screen, board):
    """Menggambar bidak berdasarkan matriks 8x8 di GameState."""
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            piece = board[r][c]
            if piece != "--":
                screen.blit(IMAGES[piece], pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Game")
    clock = pygame.time.Clock()

    gs = GameState()
    load_images()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Urutan render berlapis (Papan dulu, baru Bidak di atasnya)
        draw_board(screen)
        draw_pieces(screen, gs.board)

        clock.tick(MAX_FPS)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
