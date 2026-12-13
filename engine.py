import pygame

class GameState:
     def __init__(self):
           # Mengiterasi Papan Catur seperti bR = Black Rook, dan dll
           self.board = [["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
                         ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
                         ["--", "--", "--", "--", "--", "--", "--", "--"],
                         ["--", "--", "--", "--", "--", "--", "--", "--"],
                         ["--", "--", "--", "--", "--", "--", "--", "--"],
                         ["--", "--", "--", "--", "--", "--", "--", "--"],
                         ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
                         ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]]
           
          # Membuat Sistem dapat membaca papan catur dan bidak
           piece = self.board[row][col] # Misal klik di baris ke-6, kolom ke-4 = wp (White Pawn)

           color = piece[0] #  b = Black, w = White, -- = never
           type = piece[1] #  N = Knight, R = Rook, B = Bishop, Q = Queen, K = King, P = Pawn
           
     def make_move(self, move):
           self.board[move.start_row][move.start_col] = "--" # Menghapus bidak dari posisi awal
           self.board[move.end_row][move.end_col] = move.piece_moved # Menempatkan bidak di posisi akhir
          
     def undo_move(self, move):
           self.board[move.start_row][move.start_col] = move.piece_moved # Mengembalikan bidak ke posisi awal
           self.board[move.end_row][move.end_col] = move.piece_captured # Mengembalikan bidak yang tertangkap ke posisi akhir
           
     def get_valid_moves(self):
           return self.get_all_possible_moves() # Untuk sementara, mengembalikan semua kemungkinan gerakan
      
           for i in range(len(moves) - 1, -1): # Menghapus gerakan yang tidak valid
                move = moves[i]
                self.make_move(move)
                self.white_to_move = not self.white_to_move
                if self.in_check():
                    moves.remove(move) # Menghapus gerakan yang membuat raja dalam posisi skak
                self.white_to_move = not self.white_to_move
                self.undo_move(move)
           return moves
      
     def in_check(self):
          # 1. Mengambil Koordinat raja berdasarkan giliran pemain
          if self.white_to_move:
                king_r, king_c = self.white_king_location
                return self.square_under_attack(king_r, king_c)
          else:
                king_r, king_c = self.black_king_location
                
                # 2. Mengecek apakah raja dalam posisi skak
                return self.square_under_attack(king_r, king_c)
           
     def square_under_attack(self, r, c):
          self.white_to_move = not self.white_to_move # Mengubah giliran pemain untuk mengecek serangan lawan
          opponent_moves = self.get_all_possible_moves() # Mendapatkan semua gerakan lawan
          self.white_to_move = not self.white_to_move # Mengembalikan giliran pemain
          
          for move in opponent_moves:
                if move.end_row == r and move.end_col == c: # Jika ada gerakan lawan yang menyerang kotak (r, c)
                      return True
          return False
     
     def is_king_in_check_fast(self, r, c, my_color):
          enemy_color = 'b' if my_color == 'w' else 'w'
          
          # 1. Cek 4 arah vertikal dan horizontal (Rook & Queen)
          orthogonal = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Atas, Bawah, Kiri, Kanan
          for dr, dc in orthogonal:
                for i in range(1, 8):
                      nr, nc = r + dr * i, c + dc * i
                      if 0 <= nr < 8 and 0 <= nc < 8: break
                      piece = self.board[nr][nc]
                      if piece != "--":
                           if piece[0] == enemy_color and (piece[1] == 'R' or piece[1] == 'Q'):
                                return True # Terancam Benteng/Menteri
                      break
          
          # 2. Cek 4 arah diagonal (Bishop & Queen)
          diagonal = [(-1, -1), (-1, 1), (1, -1), (1, 1)]  # Kiri Atas, Kanan Atas, Kiri Bawah, Kanan Bawah
          for dr, dc in diagonal:
                for i in range(1, 8):
                      nr, nc = r + dr * i, c + dc * i
                      if 0 <= nr < 8 and 0 <= nc < 8: break
                      piece = self.board[nr][nc]
                      if piece != "--":
                           if piece[0] == enemy_color and (piece[1] == 'B' or piece[1] == 'Q'):
                                return True # Terancam Gajah/Menteri
                      break
                 
          knight_offset = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
          for dr, dc in knight_offset:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                      piece = self.board[nr][nc]
                      if piece != "--" and piece[0] == enemy_color and piece[1] == 'N':
                           return True # Terancam Kuda
          
          pawn_direction = -1 if my_color == 'w' else 1
          for dc in [-1, 1]:
                nr, nc = r + pawn_direction, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                      piece = self.board[nr][nc]
                      if piece != "--" and piece[0] == enemy_color and piece[1] == 'P':
                           return True # Terancam Pion
                      
          king_offset = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
          for dr, dc in king_offset:
               nr, nc = r + dr, c + dc
               if 0 <= nr < 8 and 0 <= nc < 8:
                     piece = self.board[nr][nc]
                     if piece != "--" and piece[0] == enemy_color and piece[1] == 'K':
                          return True # Raja tidak boleh bersebalahan dengan raja lawan!
                     
          return False # Tidak ada ancaman terhadap raja
     
     def square_under_attack(self, r, c):
          self.white_to_move = not self.white_to_move # Mengubah giliran pemain untuk mengecek serangan lawan
          opponent_moves = self.get_all_possible_moves() # Mendapatkan semua gerakan lawan
          self.white_to_move = not self.white_to_move # Mengembalikan giliran pemain
          
          for move in opponent_moves:
                if move.end_row == r and move.end_col == c: # Jika ada gerakan lawan yang menyerang kotak (r, c)
                      return True
          return False
     
     # Lapisan 3: Pembangkit Pergerakan (Move Generation)
     def get_all_possible_moves(self):
          moves = []
          for r in range(len(self.board)):
                for c in range(len(self.board[r])):
                      turn = self.board[r][c][0]
                      if (turn == 'w' and self.white_to_move) or (turn == 'b' and not self.white_to_move):
                           piece = self.board[r][c][1]
                           self.move_functions[piece](r, c, moves) # Memanggil fungsi gerakan sesuai jenis bidak
          return moves
     
     def get_pawn_moves(self, r, c, moves):
          if self.white_to_move: # Gerakan Pion Putih
                if self.board[r - 1][c] == "--": # Langkah maju 1 kotak
                     moves.append(Move((r, c), (r - 1, c), self.board))
                     if r == 6 and self.board[r - 2][c] == "--": # Langkah maju 2 kotak dari posisi awal
                          moves.append(Move((r, c), (r - 2, c), self.board))
                if c - 1 >= 0: # Serangan diagonal kiri
                     if self.board[r - 1][c - 1][0] == 'b': # Ada bidak hitam di kiri depan
                          moves.append(Move((r, c), (r - 1, c - 1), self.board))
                if c + 1 <= 7: # Serangan diagonal kanan
                     if self.board[r - 1][c + 1][0] == 'b': # Ada bidak hitam di kanan depan
                          moves.append(Move((r, c), (r - 1, c + 1), self.board))
          else: # Gerakan Pion Hitam
                if self.board[r + 1][c] == "--": # Langkah maju 1 kotak
                     moves.append(Move((r, c), (r + 1, c), self.board))
                     if r == 1 and self.board[r + 2][c] == "--": # Langkah maju 2 kotak dari posisi awal
                          moves.append(Move((r, c), (r + 2, c), self.board))
                if c - 1 >= 0: # Serangan diagonal kiri
                     if self.board[r + 1][c - 1][0] == 'w': # Ada bidak putih di kiri depan
                          moves.append(Move((r, c), (r + 1, c - 1), self.board))
                if c + 1 <= 7: # Serangan diagonal kanan
                     if self.board[r + 1][c + 1][0] == 'w': # Ada bidak putih di kanan depan
                          moves.append(Move((r, c), (r + 1, c + 1), self.board))
                          
     def get_rook_moves(self, r, c, moves):
               directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Atas, Bawah, Kiri, Kanan
               enemy_color = 'b' if self.white_to_move else 'w'
               
               for dr, dc in directions:
                    for i in range(1, 8):
                         nr, nc = r + dr * i, c + dc * i
                         if 0 <= nr < 8 and 0 <= nc < 8:
                              piece = self.board[nr][nc]
                              if piece == "--": # Kotak kosong
                                   moves.append(Move((r, c), (nr, nc), self.board))
                              elif piece[0] == enemy_color: # Bidak lawan
                                   moves.append(Move((r, c), (nr, nc), self.board))
                                   break # Tidak bisa melangkah lebih jauh setelah menangkap bidak lawan
                              else: # Bidak sendiri
                                   break # Tidak bisa melangkah lebih jauh setelah bertemu bidak sendiri
                         else:
                              break # Keluar dari papan
                         
     def get_knight_moves(self, r, c, moves):
          knight_moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
          ally_color = 'w' if self.white_to_move else 'b'
          
          for dr, dc in knight_moves:
               nr, nc = r + dr, c + dc
               if 0 <= nr < 8 and 0 <= nc < 8:
                    piece = self.board[nr][nc]
                    if piece[0] != ally_color: # Kotak kosong atau bidak lawan
                         moves.append(Move((r, c), (nr, nc), self.board))
                         
     def get_bishop_moves(self, r, c, moves):
          directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]  # Diagonal: Kiri Atas, Kanan Atas, Kiri Bawah, Kanan Bawah
          enemy_color = 'b' if self.white_to_move else 'w'
          
          for dr, dc in directions:
               for i in range(1, 8):
                    nr, nc = r + dr * i, c + dc * i
                    if 0 <= nr < 8 and 0 <= nc < 8:
                         piece = self.board[nr][nc]
                         if piece == "--": # Kotak kosong
                              moves.append(Move((r, c), (nr, nc), self.board))
                         elif piece[0] == enemy_color: # Bidak lawan
                              moves.append(Move((r, c), (nr, nc), self.board))
                              break # Tidak bisa melangkah lebih jauh setelah menangkap bidak lawan
                         else: # Bidak sendiri
                              break # Tidak bisa melangkah lebih jauh setelah bertemu bidak sendiri
                    else:
                         break # Keluar dari papan
                    
     def get_queen_moves(self, r, c, moves):
          self.get_rook_moves(r, c, moves)  # Gerakan Rook
          self.get_bishop_moves(r, c, moves)  # Gerakan Bishop
          
     def get_king_moves(self, r, c, moves):
          king_moves = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
          ally_color = 'w' if self.white_to_move else 'b'
          
          for dr, dc in king_moves:
               nr, nc = r + dr, c + dc
               if 0 <= nr < 8 and 0 <= nc < 8:
                    piece = self.board[nr][nc]
                    if piece[0] != ally_color: # Kotak kosong atau bidak lawan
                         moves.append(Move((r, c), (nr, nc), self.board))
                    
class Move:
     def __init__(self, start_sq, end_sq, board):
          self.start_row, self.start_col = start_sq
          self.end_row, self.end_col = end_sq
          self.piece_moved = board[self.start_row][self.start_col]
          self.piece_captured = board[self.end_row][self.end_col]
          self.move_id = (
               self.start_row * 1000 + self.start_col * 100 + self.end_row * 10 + self.end_col
          )  # Membuat ID unik untuk setiap gerakan

