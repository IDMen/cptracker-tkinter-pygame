import customtkinter as ctk
from api_codeforces import get_full_user_info
import requests
from io import BytesIO
from PIL import Image
import datetime
from api_codeforces import get_user_contests

def get_rank_color(rank):
    rank = rank.lower()

    if rank == "newbie":
        return "#9CA3AF"
    elif rank == "pupil":
        return "#22C55E"
    elif rank == "specialist":
        return "#3B82F6"
    elif rank == "expert":
        return "#A855F7"
    elif rank == "candidate master":
        return "#F59E0B"
    elif rank == "master":
        return "#EF4444"
    elif "grandmaster" in rank:
        return "#DC2626"

    return "#E2E8F0"

class ProfilePage:

    def __init__(self, parent, handle):
        self.parent = parent
        self.handle = handle
        self.build_ui()
        self.load_profile()

    def format_last_online(self, timestamp):
        if not timestamp:
            return "Last visit: unknown"

        dt = datetime.datetime.fromtimestamp(timestamp)
        now = datetime.datetime.now()
        diff = now - dt

        if diff.days == 0:
            return "Last visit: today"
        elif diff.days == 1:
            return "Last visit: yesterday"
        else:
            return f"Last visit: {diff.days} days ago"

  
    def build_ui(self):

        BG = "#0B1220"
        CARD = "#121A2B"
        TEXT = "#E2E8F0"
        SUB = "#94A3B8"

        self.main = ctk.CTkFrame(self.parent, fg_color=BG)
        self.main.pack(fill="both", expand=True)

  
        header = ctk.CTkFrame(self.main, fg_color=CARD, corner_radius=15)
        header.pack(fill="x", padx=20, pady=20)

        header.grid_columnconfigure(1, weight=1)

        
        left = ctk.CTkFrame(header, fg_color="transparent")
        left.grid(row=0, column=0, padx=20, pady=20, sticky="w")

  
        self.avatar_label = ctk.CTkLabel(left, text="")
        self.avatar_label.grid(row=0, column=0, rowspan=4, padx=10)

       
        self.name_label = ctk.CTkLabel(left, text="", font=("Arial", 22, "bold"), text_color=TEXT)
        self.name_label.grid(row=0, column=1, sticky="w")

     
        self.rank_info_label = ctk.CTkLabel(left, text="", text_color=SUB)
        self.rank_info_label.grid(row=1, column=1, sticky="w")

       

        self.last_online_label = ctk.CTkLabel(left, text="", text_color="#22C55E")
        self.last_online_label.grid(row=3, column=1, sticky="w")

        right = ctk.CTkFrame(header, fg_color="transparent")
        right.grid(row=0, column=2, padx=20, pady=20)

        def stat_card(title):
            card = ctk.CTkFrame(right, fg_color="#0F172A", corner_radius=10)
            card.pack(pady=5, fill="x")

            ctk.CTkLabel(card, text=title, text_color=SUB).pack()
            value_label = ctk.CTkLabel(card, text="", font=("Arial", 18, "bold"), text_color=TEXT)
            value_label.pack()

            return value_label

        self.rating_label = stat_card("Contest rating")
        self.contribution_label = stat_card("Contribution")


        stats_frame = ctk.CTkFrame(self.main, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20)

        def create_stat(title):
            card = ctk.CTkFrame(stats_frame, fg_color=CARD, corner_radius=12)
            card.pack(side="left", expand=True, fill="both", padx=10, pady=10)

            ctk.CTkLabel(card, text=title, text_color=SUB).pack(pady=(10, 0))
            value_label = ctk.CTkLabel(card, text="", font=("Arial", 18, "bold"), text_color=TEXT)
            value_label.pack(pady=10)

            return value_label

        self.rating_stat = create_stat("Rating")
        self.contribution_stat = create_stat("Contribution")
        self.rank_stat = create_stat("Rank")
        self.max_rating_stat = create_stat("Max rating")

       
        table_container = ctk.CTkFrame(self.main, fg_color=CARD, corner_radius=15)
        table_container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            table_container,
            text="🏆 Recent contests",
            font=("Arial", 18, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=10)

        table_frame = ctk.CTkFrame(table_container, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.scroll_frame = ctk.CTkScrollableFrame(table_frame, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True)

   
    def load_profile(self):
        user = get_full_user_info(self.handle)

        if not user:
            return
             
        self.name_label.configure(text=user["handle"])
        self.rating_label.configure(text=str(user["rating"]))
        self.contribution_label.configure(text=str(user["contribution"]))

        self.rating_stat.configure(text=str(user["rating"]))
        self.contribution_stat.configure(text=str(user["contribution"]))
        color = get_rank_color(user["rank"])

        self.rank_stat.configure(
            text=user["rank"].capitalize(),
            text_color=color)
        color = get_rank_color(user["rank"])

        self.max_rating_stat.configure(
            text=str(user["max_rating"]),
            text_color=color
        )

       
        last_online_text = self.format_last_online(user["last_online"])
        self.last_online_label.configure(text=last_online_text)

        try:
            avatar_url = user["avatar"]

            if not avatar_url.startswith("http"):
                avatar_url = "https:" + avatar_url

            response = requests.get(avatar_url)

            if response.status_code == 200:
                img = Image.open(BytesIO(response.content))

                self.avatar_ctk = ctk.CTkImage(img, size=(100, 100))
                self.avatar_label.configure(image=self.avatar_ctk)

            else:
                raise Exception("Invalid image response")

        except Exception as e:
            print("Avatar error:", e)

            fallback = Image.open("assets/logo_Cp_tracker.png")
            self.avatar_ctk = ctk.CTkImage(fallback, size=(100, 100))
            self.avatar_label.configure(image=self.avatar_ctk)
        self.load_contests()
    def load_contests(self):
        contests = get_user_contests(self.handle)

        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        contests = contests[::-1][:20]

        headers = ["#", "Contest", "Start time", "Rank", "Solved", "Δ Rating", "New rating"]
        col_weights = [1, 5, 2, 1, 1, 1, 1]

        for col, h in enumerate(headers):
            ctk.CTkLabel(
                self.scroll_frame,
                text=h,
                text_color="#94A3B8",
                anchor="w",
                font=("Arial", 12, "bold")
            ).grid(row=0, column=col, padx=10, pady=8, sticky="w")

       
        for i, w in enumerate(col_weights):
            self.scroll_frame.grid_columnconfigure(i, weight=w)

        for row_i, contest in enumerate(contests, start=1):

            delta = contest["newRating"] - contest["oldRating"]

            date = datetime.datetime.fromtimestamp(
                contest["ratingUpdateTimeSeconds"]
            ).strftime("%b/%d/%Y")

            values = [
                str(row_i),
                contest["contestName"],
                date,
                str(contest["rank"]),
                "-",
                f"{'+' if delta >= 0 else ''}{delta}",
                str(contest["newRating"])
            ]

            for col_i, v in enumerate(values):
                color = "#22C55E" if col_i == 5 and delta >= 0 else "#EF4444" if col_i == 5 else "#E2E8F0"

                ctk.CTkLabel(
                    self.scroll_frame,
                    text=v,
                    text_color=color,
                    anchor="w"
                ).grid(row=row_i, column=col_i, padx=10, pady=4, sticky="w")