import tkinter as tk
from tkinter import messagebox, filedialog
import os

# --- 1. SETUP WINDOW & RESOLUSI (PINDAH KE ATAS) ---
root = tk.Tk()


WIDTH = root.winfo_screenwidth()
HEIGHT = root.winfo_screenheight()

# Konstanta Logika
BLOCK_WIDTH = 150 
BLOCK_HEIGHT = 30
CENTER_X = WIDTH // 2  # Titik tengah otomatis menyesuaikan layar

# Setting Fullscreen
root.attributes('-fullscreen', True)

# Agar bisa keluar dari Fullscreen pakai tombol ESC (Jaga-jaga)
root.bind("<Escape>", lambda event: root.destroy())

# --- UNIT TEST ---
def test_logic_overlap():
    x1, x2 = 100, 200
    lx1, lx2 = 150, 250
    overlap = min(x2, lx2) - max(x1, lx1)
    assert overlap == 50, "Unit Test Gagal."
    print(">> Unit Test Berhasil.")

# --- CLASS LOGIKA TOWER ---
class TowerBuilder:
    def __init__(self, canvas, start_x, color, speed, min_bound, max_bound):
        self.canvas = canvas
        self.start_x = start_x
        self.color = color
        self.speed = speed 
        self.min_bound = min_bound
        self.max_bound = max_bound
        
        self.blocks = []
        self.moving_block = None
        self.direction = 1
        self.score = 0
        
        self.reset()
        
    def reset(self):
        for block in self.blocks:
            self.canvas.delete(block)
        if self.moving_block:
            self.canvas.delete(self.moving_block)
        
        self.blocks = []
        self.moving_block = None
        self.current_width = BLOCK_WIDTH
        self.current_y = HEIGHT - 100 # Jarak dari bawah disesuaikan
        self.score = 0

    def spawn_block(self):
        x = self.start_x
        y = self.current_y
        
        if y < 100: # Batas atas (Win condition)
            return "WIN" 

        self.moving_block = self.canvas.create_rectangle(
            x, y, x + self.current_width, y + BLOCK_HEIGHT,
            fill=self.color, outline="white"
        )
        return "OK"

    def move_block(self):
        if not self.moving_block: return
        
        self.canvas.move(self.moving_block, self.direction * self.speed, 0)
        coords = self.canvas.coords(self.moving_block)
        if not coords: return
            
        x1, _, x2, _ = coords
        
        if x1 <= self.min_bound:
            self.direction = 1 
        elif x2 >= self.max_bound:
            self.direction = -1 

    def drop_block(self):
        if not self.moving_block: return False

        coords = self.canvas.coords(self.moving_block)
        x1, y1, x2, y2 = coords

        if not self.blocks: 
            self.blocks.append(self.moving_block)
            self.moving_block = None
            self.current_y -= BLOCK_HEIGHT
            self.score += 1
            return True

        last = self.blocks[-1]
        lx1, ly1, lx2, ly2 = self.canvas.coords(last)

        overlap_x1 = max(x1, lx1)
        overlap_x2 = min(x2, lx2)
        overlap_width = overlap_x2 - overlap_x1

        if overlap_width <= 0: return False 

        self.canvas.delete(self.moving_block)
        new_block = self.canvas.create_rectangle(
            overlap_x1, y1, overlap_x2, y2,
            fill=self.color, outline="white"
        )
        
        self.current_width = overlap_width
        self.blocks.append(new_block)
        self.moving_block = None
        self.current_y -= BLOCK_HEIGHT
        self.score += 1
        return True

# --- CLASS UTAMA APLIKASI ---
class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tower Builder Multiplayer Pro")
        
        # Default Settings
        self.settings = {
            "speed": 10, 
            "p1_color": "red",
            "p2_color": "blue",
        }
        
        self.show_home()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def load_last_winner(self):
        try:
            with open("last_winner.txt", "r") as f:
                return f.read().strip()
        except:
            return "Belum ada data"

    def save_last_winner(self, winner, score):
        try:
            teks = f"Player {winner} (Skor: {score})"
            with open("last_winner.txt", "w") as f:
                f.write(teks)
        except Exception as e:
            print(f"Gagal simpan: {e}")

    # ================= HALAMAN HOME =================
    def show_home(self):
        self.clear_window()
        frame = tk.Frame(self.root, bg="lightgray") # Background Home Gelap biar elegan
        frame.pack(fill="both", expand=True)

        lbl_title = tk.Label(frame, text="TOWER BUILDER\nMULTIPLAYER", 
                             font=("Segoe UI", 48, "bold"), bg="darkslategray", fg="white")
        lbl_title.pack(pady=(HEIGHT//6, 20)) # Posisi menyesuaikan tinggi layar

        last_winner = self.load_last_winner()
        lbl_info = tk.Label(frame, text=f"Juara Terakhir: {last_winner}", 
                            font=("Arial", 16, "italic"), bg="darkslategray", fg="orange")
        lbl_info.pack(pady=10)

        # Tombol Play
        btn_play = tk.Button(frame, text="MULAI BERMAIN", font=("Arial", 18, "bold"), 
                             bg="green", fg="white", width=20, height=2,
                             command=self.start_game_session)
        btn_play.pack(pady=10)

        # Tombol Settings
        btn_settings = tk.Button(frame, text="PENGATURAN", font=("Arial", 18, "bold"), 
                                 bg="dodgerblue", fg="white", width=20, height=2,
                                 command=self.show_settings)
        btn_settings.pack(pady=10)

        # Tombol Keluar (PENTING UNTUK FULLSCREEN)
        btn_exit = tk.Button(frame, text="KELUAR GAME", font=("Arial", 18, "bold"), 
                             bg="firebrick", fg="white", width=20, height=2,
                             command=self.root.destroy)
        btn_exit.pack(pady=10)

    # ================= HALAMAN SETTINGS =================
    def show_settings(self):
        self.clear_window()
        frame = tk.Frame(self.root, bg="lightgray")
        frame.pack(fill="both", expand=True)
        
        lbl_title = tk.Label(frame, text="PENGATURAN", font=("Arial", 36, "bold"), bg="lightgray", fg="darkslategray")
        lbl_title.pack(pady=50)

        # Setting Speed
        lbl_speed = tk.Label(frame, text="Kecepatan Balok (1-30):", font=("Arial", 14), bg="lightgray")
        lbl_speed.pack(pady=(20, 5))
        self.ent_speed = tk.Entry(frame, font=("Arial", 14), justify='center')
        self.ent_speed.insert(0, str(self.settings["speed"]))
        self.ent_speed.pack(pady=5)

        # Setting Warna P1
        lbl_p1 = tk.Label(frame, text="Warna Player 1 (Hex/Nama):", font=("Arial", 14), bg="lightgray")
        lbl_p1.pack(pady=(20, 5))
        self.ent_p1 = tk.Entry(frame, font=("Arial", 14), justify='center', bg="white")
        self.ent_p1.insert(0, self.settings["p1_color"])
        self.ent_p1.pack(pady=5)

        # Setting Warna P2
        lbl_p2 = tk.Label(frame, text="Warna Player 2 (Hex/Nama):", font=("Arial", 14), bg="lightgray")
        lbl_p2.pack(pady=(10, 5))
        self.ent_p2 = tk.Entry(frame, font=("Arial", 14), justify='center', bg="white")
        self.ent_p2.insert(0, self.settings["p2_color"])
        self.ent_p2.pack(pady=5)

        btn_ret = tk.Button(frame, text="KEMBALI", font=("Arial", 14, "bold"), bg="gray", fg="white",
                            width=15, command=self.save_and_return)
        btn_ret.pack(pady=40)

    def save_and_return(self):
        try:
            val = int(self.ent_speed.get())
            if 1 <= val <= 50: self.settings["speed"] = val
        except: pass
        
        self.settings["p1_color"] = self.ent_p1.get()
        self.settings["p2_color"] = self.ent_p2.get()
        self.show_home()

    # ================= HALAMAN GAMEPLAY =================
    def start_game_session(self):
        self.clear_window()
        self.game = GameSession(self.root, self.settings, self.on_game_over)

    def on_game_over(self, loser, winner, score):
        self.save_last_winner(winner if winner else (2 if loser==1 else 1), score)
        self.show_game_over(loser, winner, score)

    # ================= HALAMAN GAME OVER =================
    def show_game_over(self, loser, winner, score):
        self.clear_window()
        frame = tk.Frame(self.root, bg="lightgray")
        frame.pack(fill="both", expand=True)

        if winner:
            msg = f"PLAYER {winner} WINS!!"
            sub = "(Perfect Stack)"
        else:
            real_winner = 2 if loser == 1 else 1
            msg = f"PLAYER {real_winner} WINS!!"
            sub = f"(Player {loser} Missed)"
            
        lbl_msg = tk.Label(frame, text=msg, font=("Arial", 42, "bold"), bg="gray", fg="lightgray")
        lbl_msg.pack(pady=(HEIGHT//4, 10))
        
        lbl_score = tk.Label(frame, text=f"Score: {score}\n{sub}", font=("Arial", 20), bg="lightgray")
        lbl_score.pack(pady=10)

        # Container Tombol
        btn_frame = tk.Frame(frame, bg="lightgray")
        btn_frame.pack(pady=50)

        btn_restart = tk.Button(btn_frame, text="MAIN LAGI", font=("Arial", 14, "bold"), 
                                bg="green", fg="white", width=15, height=2,
                                command=self.start_game_session)
        btn_restart.grid(row=0, column=0, padx=20)

        btn_home = tk.Button(btn_frame, text="MENU UTAMA", font=("Arial", 14, "bold"), 
                             bg="dodgerblue", fg="white", width=15, height=2,
                             command=self.show_home)
        btn_home.grid(row=0, column=1, padx=20)

# --- CLASS GAME SESSION ---
class GameSession:
    def __init__(self, root, settings, game_over_callback):
        self.root = root
        self.settings = settings
        self.callback = game_over_callback
        self.is_running = True
        
        # 1. Setup Canvas Fullscreen Hitam
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # 2. Garis Tengah Putih (Pembatas)
        self.canvas.create_line(CENTER_X, 0, CENTER_X, HEIGHT, 
                                dash=(15, 15), width=4, fill="white")

        # 3. Inisialisasi Tower (Posisi menyesuaikan lebar layar)
        # Player 1 di posisi 1/4 layar, Player 2 di posisi 3/4 layar
        p1_x = WIDTH // 4
        p2_x = (WIDTH // 4) * 3

        self.tower1 = TowerBuilder(self.canvas, p1_x, self.settings["p1_color"], self.settings["speed"], 
                                   min_bound=0, max_bound=CENTER_X)
        
        self.tower2 = TowerBuilder(self.canvas, p2_x, self.settings["p2_color"], self.settings["speed"], 
                                   min_bound=CENTER_X, max_bound=WIDTH)

        # Label Info
        self.lbl_info = self.canvas.create_text(
            CENTER_X, 50, text="PLAYER 1 START!", 
            font=("Arial", 28, "bold"), fill="white"
        )
        self.lbl_sub = self.canvas.create_text(
            CENTER_X, 90, text="(Tekan SPASI untuk drop)", font=("Arial", 14), fill="lightgray"
        )

        self.root.bind("<space>", self.handle_input)
        
        self.player_turn = 1
        self.next_turn()
        self.game_loop()

    def next_turn(self):
        if not self.is_running: return

        if self.player_turn == 1:
            status = self.tower1.spawn_block()
            txt = "GILIRAN PLAYER 1"
            col = self.settings["p1_color"]
        else:
            status = self.tower2.spawn_block()
            txt = "GILIRAN PLAYER 2"
            col = self.settings["p2_color"]
        
        self.canvas.itemconfig(self.lbl_info, text=txt, fill=col)

        if status == "WIN":
            self.end_game(winner=self.player_turn)

    def handle_input(self, event):
        if not self.is_running: return

        active = self.tower1 if self.player_turn == 1 else self.tower2
        success = active.drop_block()

        if not success:
            self.end_game(loser=self.player_turn)
            return

        self.player_turn = 2 if self.player_turn == 1 else 1
        self.next_turn()

    def game_loop(self):
        if not self.is_running: return

        self.tower1.move_block()
        self.tower2.move_block()
        
        self.root.after(30, self.game_loop)

    def end_game(self, loser=None, winner=None):
        self.is_running = False
        self.root.unbind("<space>")
        score = max(self.tower1.score, self.tower2.score)
        self.callback(loser, winner, score)

# --- MULAI APLIKASI ---
print("--- Memulai Mode Fullscreen ---")
test_logic_overlap()

try:
    app = MainApp(root)
    root.mainloop()
except Exception as e:
    print(f"Error: {e}")