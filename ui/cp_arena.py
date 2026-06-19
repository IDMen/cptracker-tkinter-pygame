import customtkinter as ctk
import subprocess
import sys
import os



class Cp_arenaPage:
    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        self.BG = "#0B1220"
        self.CARD = "#121A2B"
        self.HOVER = "#1E293B"
        self.TEXT = "#E2E8F0"
        self.build_ui()

    def build_ui(self):
        self.frame = ctk.CTkFrame(self.parent, fg_color=self.BG)
        self.frame.pack(fill="both", expand=True)
        title = ctk.CTkLabel(
            self.frame,
            text="🎮 CP Arena",
            font=("Arial", 26, "bold"),
            text_color=self.TEXT
        )
        title.pack(pady=(20, 10))

        subtitle = ctk.CTkLabel(
            self.frame,
            text="Choose a game",
            text_color="#94A3B8"
        )
        subtitle.pack(pady=(0, 20))
        grid = ctk.CTkFrame(self.frame, fg_color="transparent")
        grid.pack(expand=True, fill="both", padx=20, pady=20)
        grid.grid_columnconfigure((0, 1), weight=1)
        grid.grid_rowconfigure((0, 1), weight=1)
        self.create_themed_card(
            grid,
            emoji="🗺️",
            title="Pathfinder",
            subtitle="Graph · BFS · Shortest path",
            bg="#0f2027",       
            hover_bg="#0d2d1a",
            border="#2d6a4f",
            title_color="#4ade80",
            sub_color="#86efac",
            command=self.open_game1,
            row=0, col=0
        )
        self.create_themed_card(
            grid,
            emoji="🗼",
            title="Hanoi",
            subtitle="Recursion · Stack · DP",
            bg="#12071e",        
            hover_bg="#1a0d35",
            border="#6d28d9",
            title_color="#c4b5fd",
            sub_color="#ddd6fe",
            command=self.open_game2,
            row=0, col=1
        )
        self.create_card(grid, "🔥 Game 3", self.open_game3, 1, 0)
        self.create_card(grid, "🏆 Game 4", self.open_game4, 1, 1)

    def create_themed_card(self, parent, emoji, title, subtitle,
                           bg, hover_bg, border,
                           title_color, sub_color,
                           command, row, col):

        frame = ctk.CTkFrame(
            parent,
            fg_color=bg,
            border_color=border,
            border_width=1,
            corner_radius=15
        )
        frame.grid(row=row, column=col, sticky="nsew", padx=15, pady=15)
        for widget in (frame,):
            widget.bind("<Button-1>", lambda e: command())
            widget.bind("<Enter>",    lambda e, f=frame: f.configure(fg_color=hover_bg))
            widget.bind("<Leave>",    lambda e, f=frame, b=bg: f.configure(fg_color=b))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(expand=True)

        emoji_lbl = ctk.CTkLabel(
            inner,
            text=emoji,
            font=("Arial", 32),
            text_color=title_color
        )
        emoji_lbl.pack(pady=(0, 6))
        emoji_lbl.bind("<Button-1>", lambda e: command())

        title_lbl = ctk.CTkLabel(
            inner,
            text=title,
            font=("Arial", 18, "bold"),
            text_color=title_color
        )
        title_lbl.pack()
        title_lbl.bind("<Button-1>", lambda e: command())

        sub_lbl = ctk.CTkLabel(
            inner,
            text=subtitle,
            font=("Arial", 12),
            text_color=sub_color
        )
        sub_lbl.pack(pady=(4, 0))
        sub_lbl.bind("<Button-1>", lambda e: command())
    def create_card(self, parent, text, command, row, col):
        btn = ctk.CTkButton(
            parent,
            text=text,
            fg_color=self.CARD,
            hover_color=self.HOVER,
            text_color=self.TEXT,
            height=120,
            corner_radius=15,
            command=command
        )
        btn.grid(row=row, column=col, sticky="nsew", padx=15, pady=15)
    def open_game1(self):
        self.launch_game("games/pathfinder/main.py")

    def open_game2(self):
        self.launch_game("games/hanoi/main.py")

    def open_game3(self):
        print("Game 3 coming soon 🚀")

    def open_game4(self):
        print("Game 4 coming soon 🚀")

    def launch_game(self, relative_path):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        full_path = os.path.join(base_dir, relative_path)
        subprocess.Popen([sys.executable, full_path])