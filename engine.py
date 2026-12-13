class GameState:
    def __init__(self):
        # Papan 8x8: karakter pertama = warna ('w'/'b'), kedua = jenis bidak
        # "--" menandakan petak kosong
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
        ]
        self.move_functions = {
            "P": self.get_pawn_moves,
            "R": self.get_rook_moves,
            "N": self.get_knight_moves,
            "B": self.get_bishop_moves,
            "Q": self.get_queen_moves,
            "K": self.get_king_moves,
        }
        self.white_to_move = True
        self.move_log = []
        self.white_king_location = (7, 4)
        self.black_king_location = (0, 4)
        self.checkmate = False
        self.stalemate = False
        self.enpassant_possible = ()  # Menyimpan koordinat petak yang dilompati
        self.enpassant_possible_log = [self.enpassant_possible]
        self.is_enpassant_move = False

        self.move_functions = {
          "P": self.get_pawn_moves, "R": self.get_rook_moves,
          "N": self.get_knight_moves, "B": self.get_bishop_moves,
          "Q": self.get_queen_moves, "K": self.get_king_moves
        }
        self.white_king_location = (7, 4)
        self.black_king_location = (0, 4)
        
        self.is_castle_move = False
        self.current_castling_rights = CastleRights(True, True, True, True)
        self.castle_rights_log = [CastleRights(True, True, True, True)]

       
    def make_move(self, move):
        """Mengeksekusi langkah di papan dan menyimpannya ke move_log."""
        self.board[move.start_row][move.start_col] = "--"
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.move_log.append(move)
        self.white_to_move = not self.white_to_move  # Ganti giliran

                # Pastikan blok ini ada di dalam def make_move(self, move):
        if move.is_castle_move:
            if move.end_col - move.start_col == 2:  # Rokade Kanan (Kingside)
                self.board[move.end_row][move.end_col - 1] = self.board[move.end_row][move.end_col + 1]
                self.board[move.end_row][move.end_col + 1] = "--"
                self.update_castle_rights(move)
            else:                                   # Rokade Kiri (Queenside)
                self.board[move.end_row][move.end_col + 1] = self.board[move.end_row][move.end_col - 2]
                self.board[move.end_row][move.end_col - 2] = "--"
                self.update_castle_rights(move)
                
        # Perbarui lokasi raja jika raja yang bergerak
        if move.piece_moved == "wK":
            self.white_king_location = (move.end_row, move.end_col)
        elif move.piece_moved == "bK":
            self.black_king_location = (move.end_row, move.end_col)

        # Promosi pion otomatis menjadi Menteri (bisa dikembangkan jadi pilihan UI)
        if move.is_pawn_promotion:
            self.board[move.end_row][move.end_col] = move.piece_moved[0] + "Q"
            
        # 1. Jika langkah ini memakai En Passant, hapus pion lawan yang ada DI SAMPING pion kita
        if move.is_enpassant_move:
            self.board[move.start_row][move.end_col] = "--"

        # 2. Pasang sticky note baru jika Pion baru saja lompat 2 petak, selain itu buang!
        if move.piece_moved[1] == "P" and abs(move.start_row - move.end_row) == 2:
            self.enpassant_possible = ((move.start_row + move.end_row) // 2, move.start_col)
        else:
            self.enpassant_possible = ()

        self.enpassant_possible_log.append(self.enpassant_possible)
        
        self.update_castle_rights(move)
        self.castle_rights_log.append(
            CastleRights(
                self.current_castling_rights.wks, self.current_castling_rights.bks,
                self.current_castling_rights.wqs, self.current_castling_rights.bqs,
            )
        )

    def undo_move(self):
        if len(self.move_log) == 0:
            return
        move = self.move_log.pop()
        self.board[move.start_row][move.start_col] = move.piece_moved
        self.board[move.end_row][move.end_col] = move.piece_captured
        self.white_to_move = not self.white_to_move

        if move.piece_moved == "wK":
            self.white_king_location = (move.start_row, move.start_col)
        elif move.piece_moved == "bK":
            self.black_king_location = (move.start_row, move.start_col)

        # 1. Kembalikan kondisi En Passant
        if move.is_enpassant_move:
            self.board[move.end_row][move.end_col] = "--"
            self.board[move.start_row][move.end_col] = move.piece_captured
        self.enpassant_possible_log.pop()
        self.enpassant_possible = self.enpassant_possible_log[-1]

        # Ganti bagian castle_rights_log di undo_move() dengan ini:
        if len(self.castle_rights_log) > 1:
            self.castle_rights_log.pop()
        new_rights = self.castle_rights_log[-1]
        self.current_castling_rights = CastleRights(
            new_rights.wks, new_rights.bks, new_rights.wqs, new_rights.bqs
        )

        # 2. Kembalikan hak rokade dari log (cukup SATU blok ini saja)
        if len(self.castle_rights_log) > 1:
            self.castle_rights_log.pop()
        new_rights = self.castle_rights_log[-1]
        self.current_castling_rights = CastleRights(
            new_rights.wks, new_rights.bks, new_rights.wqs, new_rights.bqs
        )

        # 3. Kembalikan posisi Benteng ke pojok jika membatalkan Rokade
        if move.is_castle_move:
            if move.end_col - move.start_col == 2:
                self.board[move.end_row][move.end_col + 1] = self.board[move.end_row][move.end_col - 1]
                self.board[move.end_row][move.end_col - 1] = "--"
            else:
                self.board[move.end_row][move.end_col - 2] = self.board[move.end_row][move.end_col + 1]
                self.board[move.end_row][move.end_col + 1] = "--"


        self.checkmate = False
        self.stalemate = False


    def get_valid_moves(self):
        """Menghasilkan semua langkah LEGAL (memfilter langkah yang membuat Raja skak)."""
        # 1. Ambil semua langkah mentah (pseudo-legal)
        moves = self.get_all_possible_moves()
        
        if self.white_to_move:
            self.get_castle_moves(self.white_king_location[0], self.white_king_location[1], moves)
        else:
            self.get_castle_moves(self.black_king_location[0], self.black_king_location[1], moves)

        # 2. Iterasi mundur agar aman saat menghapus elemen dari list
        for i in range(len(moves) - 1, -1, -1):
            self.make_move(moves[i])
            # Kembalikan giliran sementara untuk mengecek raja pemain yang baru melangkah
            self.white_to_move = not self.white_to_move
            if self.in_check():
                moves.remove(moves[i])  # Ilegal: raja sendiri jadi skak
            self.white_to_move = not self.white_to_move
            self.undo_move()

        # 3. Cek kondisi akhir permainan
        if len(moves) == 0:
            if self.in_check():
                self.checkmate = True
            else:
                self.stalemate = True
        else:
            self.checkmate = False
            self.stalemate = False

        return moves

    def in_check(self):
        """Mengecek apakah raja pemain yang sedang mendapat giliran dalam posisi skak."""
        if self.white_to_move:
            return self.square_under_attack(*self.white_king_location)
        else:
            return self.square_under_attack(*self.black_king_location)

    def square_under_attack(self, r, c):
        """Mengecek apakah petak (r, c) sedang diserang oleh bidak lawan."""
        self.white_to_move = not self.white_to_move  # Pindah ke sudut pandang lawan
        opp_moves = self.get_all_possible_moves()
        self.white_to_move = not self.white_to_move  # Kembalikan giliran asli
        for move in opp_moves:
            if move.end_row == r and move.end_col == c:
                return True
        return False

    def get_all_possible_moves(self):
        """Mengumpulkan semua langkah mentah tanpa mempedulikan kondisi skak."""
        moves = []
        turn_color = "w" if self.white_to_move else "b"
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece[0] == turn_color:
                    self.move_functions[piece[1]](r, c, moves)
        return moves

    # --- FUNGSI GERAK MASING-MASING BIDAK ---

    def get_pawn_moves(self, r, c, moves):
        move_dir = -1 if self.white_to_move else 1
        start_row = 6 if self.white_to_move else 1
        enemy_color = "b" if self.white_to_move else "w"

        if 0 <= r + move_dir < 8 and self.board[r + move_dir][c] == "--":
            moves.append(Move((r, c), (r + move_dir, c), self.board))
            if r == start_row and self.board[r + 2 * move_dir][c] == "--":
                moves.append(Move((r, c), (r + 2 * move_dir, c), self.board))

        for dc in [-1, 1]:
            if 0 <= c + dc < 8 and 0 <= r + move_dir < 8:
                if self.board[r + move_dir][c + dc][0] == enemy_color:
                    moves.append(Move((r, c), (r + move_dir, c + dc), self.board))
                                        
        # Di dalam loop makan diagonal (for dc in [-1, 1]:):
        if (r + move_dir, c + dc) == self.enpassant_possible:
            moves.append(Move((r, c), (r + move_dir, c + dc), self.board, is_enpassant_move=True))

    def get_sliding_moves(self, r, c, directions, moves):
        enemy_color = "b" if self.white_to_move else "w"
        for dr, dc in directions:
            for i in range(1, 8):
                end_row, end_col = r + dr * i, c + dc * i
                if 0 <= end_row < 8 and 0 <= end_col < 8:
                    end_piece = self.board[end_row][end_col]
                    if end_piece == "--":
                        moves.append(Move((r, c), (end_row, end_col), self.board))
                    elif end_piece[0] == enemy_color:
                        moves.append(Move((r, c), (end_row, end_col), self.board))
                        break
                    else:
                        break
                else:
                    break

    def get_rook_moves(self, r, c, moves):
        self.get_sliding_moves(r, c, [(-1, 0), (0, -1), (1, 0), (0, 1)], moves)

    def get_bishop_moves(self, r, c, moves):
        self.get_sliding_moves(r, c, [(-1, -1), (-1, 1), (1, -1), (1, 1)], moves)

    def get_queen_moves(self, r, c, moves):
        self.get_rook_moves(r, c, moves)
        self.get_bishop_moves(r, c, moves)

    def get_stepping_moves(self, r, c, offsets, moves):
        ally_color = "w" if self.white_to_move else "b"
        for dr, dc in offsets:
            end_row, end_col = r + dr, c + dc
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                if self.board[end_row][end_col][0] != ally_color:
                    moves.append(Move((r, c), (end_row, end_col), self.board))

    def get_knight_moves(self, r, c, moves):
        offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                   (1, -2), (1, 2), (2, -1), (2, 1)]
        self.get_stepping_moves(r, c, offsets, moves)

    def get_king_moves(self, r, c, moves):
        offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
                   (0, 1), (1, -1), (1, 0), (1, 1)]
        self.get_stepping_moves(r, c, offsets, moves)

    def get_castle_moves(self, r, c, moves):
        # Pengaman wajib: Rokade hanya sah jika Raja masih berdiri di posisi awalnya (kolom 4)
        if c != 4 or (self.white_to_move and r != 7) or (not self.white_to_move and r != 0):
            return
        if self.square_under_attack(r, c):
            return
        # Rokade Sisi Raja (Kingside / kanan)
        if (self.white_to_move and self.current_castling_rights.wks) or (
            not self.white_to_move and self.current_castling_rights.bks
        ):
            if self.board[r][c + 1] == "--" and self.board[r][c + 2] == "--":
                if not self.square_under_attack(r, c + 1) and not self.square_under_attack(r, c + 2):
                    moves.append(Move((r, c), (r, c + 2), self.board, is_castle_move=True))

        # Rokade Sisi Menteri (Queenside / kiri)
        if (self.white_to_move and self.current_castling_rights.wqs) or (
            not self.white_to_move and self.current_castling_rights.bqs
        ):
            if self.board[r][c - 1] == "--" and self.board[r][c - 2] == "--" and self.board[r][c - 3] == "--":
                if not self.square_under_attack(r, c - 1) and not self.square_under_attack(r, c - 2):
                    moves.append(Move((r, c), (r, c - 2), self.board, is_castle_move=True))

    def update_castle_rights(self, move):
        if move.piece_moved == "wK":
            self.current_castling_rights.wks = False
            self.current_castling_rights.wqs = False
        elif move.piece_moved == "bK":
            self.current_castling_rights.bks = False
            self.current_castling_rights.bqs = False
        elif move.piece_moved == "wR":
            if move.start_row == 7:
                if move.start_col == 0:
                    self.current_castling_rights.wqs = False
                elif move.start_col == 7:
                    self.current_castling_rights.wks = False
        elif move.piece_moved == "bR":
            if move.start_row == 0:
                if move.start_col == 0:
                    self.current_castling_rights.bqs = False
                elif move.start_col == 7:
                    self.current_castling_rights.bks = False

        # Jika Benteng dimakan sebelum sempat bergerak
        if move.piece_captured == "wR":
            if move.end_row == 7:
                if move.end_col == 0:
                    self.current_castling_rights.wqs = False
                elif move.end_col == 7:
                    self.current_castling_rights.wks = False
        elif move.piece_captured == "bR":
            if move.end_row == 0:
                if move.end_col == 0:
                    self.current_castling_rights.bqs = False
                elif move.end_col == 7:
                    self.current_castling_rights.bks = False
                    
    def get_chess_notation(self):
        start_file = chr(ord("a") + self.start_col)
        start_rank = str(8 - self.start_row)
        end_file = chr(ord("a") + self.end_col)
        end_rank = str(8 - self.end_row)
        return start_file + start_rank + end_file + end_rank


         
class CastleRights:
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs


class Move:
    # Pemetaan koordinat matriks ke notasi catur standar (misal (6, 4) -> "e2")
    ranks_to_rows = {"1": 7, "2": 6, "3": 5, "4": 4, "5": 3, "6": 2, "7": 1, "8": 0}
    rows_to_ranks = {v: k for k, v in ranks_to_rows.items()}
    files_to_cols = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4, "f": 5, "g": 6, "h": 7}
    cols_to_files = {v: k for k, v in files_to_cols.items()}

    # CUKUP SATU __init__ YANG MENGGABUNGKAN SEMUANYA:
    def __init__(self, start_sq, end_sq, board, is_enpassant_move=False, is_castle_move=False):
        self.start_row, self.start_col = start_sq
        self.end_row, self.end_col = end_sq
        self.piece_moved = board[self.start_row][self.start_col]
        self.piece_captured = board[self.end_row][self.end_col]

        # 1. Cek Promosi Pion
        self.is_pawn_promotion = (
            (self.piece_moved == "wP" and self.end_row == 0)
            or (self.piece_moved == "bP" and self.end_row == 7)
        )

        # 2. Cek En Passant
        self.is_enpassant_move = is_enpassant_move
        if self.is_enpassant_move:
            self.piece_captured = "wP" if self.piece_moved == "bP" else "bP"

        # 3. Cek Castling (Rokade)
        self.is_castle_move = is_castle_move

        # ID unik untuk membandingkan dua objek Move
        self.move_id = (
            self.start_row * 1000 + self.start_col * 100 + self.end_row * 10 + self.end_col
        )

    def __eq__(self, other):
        if isinstance(other, Move):
            return self.move_id == other.move_id
        return False
    
    def get_chess_notation(self):
        # 1. Notasi khusus Rokade
        if self.is_castle_move:
            return "O-O" if self.end_col == 6 else "O-O-O"

        start_file = chr(ord("a") + self.start_col)
        end_sq = chr(ord("a") + self.end_col) + str(8 - self.end_row)
        piece_type = self.piece_moved[1]
        is_capture = self.piece_captured != "--"

        # 2. Notasi khusus Pion (tanpa huruf 'P')
        if piece_type == "P":
            notation = f"{start_file}x{end_sq}" if is_capture else end_sq
            if self.is_pawn_promotion:
                notation += "=Q"
            return notation

        # 3. Notasi Bidak Perwira (N, B, R, Q, K)
        capture_mark = "x" if is_capture else ""
        return f"{piece_type}{capture_mark}{end_sq}"

