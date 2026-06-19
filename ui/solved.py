import customtkinter as ctk
import datetime
from api_codeforces import get_solved_problems


class SolvedPage:

    def __init__(self, parent, handle):
        self.parent = parent
        self.handle = handle

        self.build_ui()
        self.load_solved()

    def build_ui(self):
        BG = "#0B1220"
        CARD = "#121A2B"
        TEXT = "#E2E8F0"

        self.main = ctk.CTkFrame(self.parent, fg_color=BG)
        self.main.pack(fill="both", expand=True)

        container = ctk.CTkFrame(self.main, fg_color=CARD, corner_radius=15)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            container,
            text="✅ Solved Problems",
            font=("Arial", 20, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=15)

        self.scroll_frame = ctk.CTkScrollableFrame(container, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def load_solved(self):
        problems = get_solved_problems(self.handle)

        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        headers = ["#", "Problem", "Contest", "Rating", "Tags", "Solved at", "Verdict"]
        col_weights = [1, 4, 2, 1, 4, 2, 2]

       
        for col, h in enumerate(headers):
            ctk.CTkLabel(
                self.scroll_frame,
                text=h,
                text_color="#94A3B8",
                font=("Arial", 12, "bold"),
                anchor="w"
            ).grid(row=0, column=col, padx=10, pady=8, sticky="w")

        for i, w in enumerate(col_weights):
            self.scroll_frame.grid_columnconfigure(i, weight=w)

        for row_i, p in enumerate(problems, start=1):

            date = datetime.datetime.fromtimestamp(
                p["time"]
            ).strftime("%b/%d/%Y")

            values = [
                str(row_i),
                p["name"],
                f'{p["contestId"]}{p["index"]}',
                str(p["rating"]),
                p["tags"],
                date,
                "Accepted"
            ]

            for col_i, value in enumerate(values):

                if col_i == 3:
                    color = "#22C55E"


                elif col_i == 6:
                    label = ctk.CTkLabel(
                        self.scroll_frame,
                        text="✔ Accepted",
                        text_color="#22C55E",
                        fg_color="#0F2A1D",  
                        corner_radius=8,
                        padx=10,
                        pady=2
                    )
                    label.grid(row=row_i, column=col_i, padx=10, pady=4, sticky="w")
                    continue

                else:
                    color = "#E2E8F0"

                ctk.CTkLabel(
                    self.scroll_frame,
                    text=value,
                    text_color=color,
                    anchor="w",
                    wraplength=300 if col_i == 4 else 0
                ).grid(row=row_i, column=col_i, padx=10, pady=4, sticky="w")