import customtkinter as ctk
from PIL import Image
from ui.profile import ProfilePage
from ui.todo import TodoPage
from ui.contests import ContestsPage
from ui.solved import SolvedPage
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from api_codeforces import get_solved_problems
from ui.cp_arena import Cp_arenaPage

class Dashboard:

    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        self.handle = username
        self.sidebar_visible = True
        self.menu_buttons = {}
        self.build_ui()
        
    def build_ui(self):

        self.BG = "#0B1220"
        self.CARD = "#121A2B"
        self.SIDEBAR = "#0F172A"
        self.HOVER = "#1E293B"
        self.TEXT = "#E2E8F0"
        self.SUB = "#94A3B8"
        
        self.main = ctk.CTkFrame(self.parent, fg_color=self.BG)
        self.main.pack(fill="both", expand=True)
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=0)
        self.main.grid_columnconfigure(1, weight=1)
        
        self.topbar = ctk.CTkFrame(self.main, fg_color=self.CARD, height=60)
        self.topbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.topbar.grid_columnconfigure(1, weight=1)

        self.menu_btn = ctk.CTkButton(
            self.topbar,
            text="☰",
            width=40,
            fg_color="transparent",
            hover_color=self.HOVER,
            command=self.toggle_sidebar
        )
        self.menu_btn.grid(row=0, column=0, padx=10, pady=10)

        ctk.CTkLabel(
            self.topbar,
            text="Dashboard",
            font=("Arial", 22, "bold"),
            text_color=self.TEXT
        ).grid(row=0, column=1, sticky="w")

        self.sidebar = ctk.CTkFrame(self.main, width=230, fg_color=self.SIDEBAR)
        self.sidebar.grid(row=1, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        self.sidebar.grid_columnconfigure(0, weight=1)

        self.logo_img = ctk.CTkImage(
            Image.open("assets/logo_Cp_tracker.png"),
            size=(80, 80)
        )
        ctk.CTkLabel(self.sidebar, image=self.logo_img, text="").grid(
            row=0, column=0, pady=(20, 5)
        )
        ctk.CTkLabel(
            self.sidebar,
            text="CP Tracker",
            font=("Arial", 18, "bold"),
            text_color=self.TEXT
        ).grid(row=1, column=0, pady=(0, 20))

        # ===== MENU BUTTONS =====
        self.create_menu_button("dashboard", "🏠 Dashboard", self.show_Dashboard, 2, True)
        self.create_menu_button("profile", "👤 Profile", self.show_profile, 3)
        self.create_menu_button("contests", "🏆 Contests", self.show_contests, 4)
        self.create_menu_button("Cp_Arena", "🎮 Cp Arena", self.show_cp_arena, 5)

        # ===== PROBLEMS BUTTON (FIXED ORDER) =====
        self.problems_open = False

        self.problems_btn = ctk.CTkButton(
            self.sidebar,
            text="📘 Problems ▼",
            anchor="w",
            fg_color="transparent",
            hover_color=self.HOVER,
            text_color=self.SUB,
            height=45,
            corner_radius=8,
            command=self.toggle_problems
        )
        self.problems_btn.grid(row=6, column=0, sticky="ew", padx=15, pady=5)

        # ===== SUBMENU =====
        self.submenu = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.submenu.grid(row=7, column=0, sticky="ew", padx=25)
        self.submenu.grid_remove()

        self.create_submenu_button("solved", "✔ Solved", self.show_solved)
        self.create_submenu_button("todo", "📂 To Do", self.show_todo)
        self.sidebar.grid_rowconfigure(99, weight=1)

        ctk.CTkButton(
            self.sidebar,
            text="🚪 Logout",
            anchor="w",
            fg_color="transparent",
            hover_color="#7F1D1D",
            text_color="#F87171",
            height=45,
            command=self.logout
        ).grid(row=100, column=0, sticky="ew", padx=15, pady=15)

        self.content = ctk.CTkFrame(self.main, fg_color=self.BG)
        self.content.grid(row=1, column=1, sticky="nsew")

        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.show_Dashboard()
        
    def create_menu_button(self, name, text, command, row, active=False):

        btn = ctk.CTkButton(
            self.sidebar,
            text=text,
            anchor="w",
            fg_color=self.HOVER if active else "transparent",
            hover_color=self.HOVER,
            text_color=self.TEXT if active else self.SUB,
            height=45,
            corner_radius=8,
            command=lambda: self.switch_page(name, command)
        )

        btn.grid(row=row, column=0, sticky="ew", padx=15, pady=5)
        self.menu_buttons[name] = btn

    def create_submenu_button(self, name, text, command):

        btn = ctk.CTkButton(
            self.submenu,
            text=text,
            anchor="w",
            fg_color="transparent",
            hover_color=self.HOVER,
            text_color=self.SUB,
            height=35,
            command=lambda: self.switch_page(name, command)
        )

        btn.pack(fill="x", pady=2)
        self.menu_buttons[name] = btn

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def switch_page(self, name, command):

        for btn in self.menu_buttons.values():
            btn.configure(fg_color="transparent", text_color=self.SUB)

        if name in self.menu_buttons:
            self.menu_buttons[name].configure(
                fg_color=self.HOVER,
                text_color=self.TEXT
            )

        command()

    def show_Dashboard(self):
        from api_codeforces import get_full_user_info as get_user_info

        user = get_user_info(self.handle)

        rating = user.get("rating", "N/A")
        rank = user.get("rank", "Unknown")
        max_rating = user.get("maxRating", "N/A")
        max_rank = user.get("maxRank", rank)
        self.clear_content()

        scroll = ctk.CTkScrollableFrame(self.content, fg_color=self.BG)
        scroll.pack(fill="both", expand=True)

        ctk.CTkLabel(
            scroll,
            text="Dashboard",
            font=("Arial", 26, "bold"),
            text_color=self.TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            scroll,
            text="Overview of your competitive programming journey",
            text_color=self.SUB
        ).pack(anchor="w", padx=20, pady=(0, 20))

        cards_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20)

        def card(title, value, color=None):
            c = ctk.CTkFrame(cards_frame, fg_color=self.CARD, corner_radius=12)
            c.pack(side="left", expand=True, fill="both", padx=10)

            ctk.CTkLabel(c, text=title, text_color=self.SUB).pack(pady=(10, 0))

            ctk.CTkLabel(
                c,
                text=value,
                font=("Arial", 20, "bold"),
                text_color=color if color else self.TEXT
            ).pack(pady=10)
        rank_color = get_rank_color(rank)
        max_rank_color = get_rank_color(max_rank)

        card("Rating", str(rating))
        card("Rank", rank.capitalize(), rank_color)

        tag_card = ctk.CTkFrame(cards_frame, fg_color=self.CARD, corner_radius=12)
        tag_card.pack(side="left", expand=True, fill="both", padx=10)

        ctk.CTkLabel(
            tag_card,
            text="Recent TAG concentration",
            text_color=self.SUB
        ).pack(pady=(10, 0))

        self.tag_stat = ctk.CTkLabel(
            tag_card,
            text="...",
            font=("Arial", 20, "bold"),
            text_color="#60A5FA"
        )
        self.tag_stat.pack(pady=10)


        problems_for_rating = get_solved_problems(self.handle)
        rating_count_for_card = count_ratings(problems_for_rating)
        max_rating_bucket = get_max_rating_bucket(rating_count_for_card)

        card("Max problems by rate", str(max_rating_bucket), "#F59E0B")

        if max_rating == "N/A":
            card("Max Rating", "N/A", "#64748B")
        else:
            card("Max Rating", str(max_rating), max_rank_color)

        middle = ctk.CTkFrame(scroll, fg_color="transparent")
        middle.pack(fill="both", expand=True, padx=20, pady=20)

        middle.grid_columnconfigure((0,1), weight=1)


        graph = ctk.CTkFrame(middle, fg_color=self.CARD, corner_radius=15)
        graph.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=10)

        ctk.CTkLabel(
            graph,
            text="📈 Rating Progress",
            text_color=self.TEXT
        ).pack(pady=10)

        self.graph_frame = ctk.CTkFrame(graph, fg_color="#121A2B")
        self.graph_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.load_rating_progress_chart()

        lower = ctk.CTkFrame(scroll, fg_color="transparent")
        lower.pack(fill="both", expand=True, padx=20)

        lower.grid_columnconfigure(0, weight=1)
        lower.grid_columnconfigure(1, weight=1)
        lower.grid_rowconfigure(0, weight=1)


        tags = ctk.CTkFrame(lower, fg_color=self.CARD, corner_radius=15)
        tags.grid(row=0, column=0, sticky="nsew", padx=(10,5), pady=10)

        ctk.CTkLabel(tags, text="Last 100 Problems Concentration", text_color=self.TEXT).pack(pady=10)

   
        self.tags_frame = ctk.CTkFrame(tags, fg_color="#121A2B")
        self.tags_frame.pack(fill="both", expand=True, padx=10, pady=10)

     
        self.load_tag_chart()

        dist = ctk.CTkFrame(lower, fg_color=self.CARD, corner_radius=15)
        dist.grid(row=0, column=1, sticky="nsew", padx=(5,10), pady=10)

        ctk.CTkLabel(dist, text="Last 100 Problems Ratings Distribution", text_color=self.TEXT).pack(pady=10)
        self.dist_frame = ctk.CTkFrame(dist, fg_color="#121A2B")
        self.dist_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_rating_chart()
       
    def show_profile(self):
        self.clear_content()
        ProfilePage(self.content, self.handle)

    def show_contests(self):
        self.clear_content()
        ContestsPage(self.content, self.username)
    
    def show_cp_arena(self):
        self.clear_content()
        Cp_arenaPage(self.content, self.username)

    def show_solved(self):
        self.clear_content()
        SolvedPage(self.content, self.handle)

    def show_todo(self):
        self.clear_content()
        TodoPage(self.content, self.username)
    

    def load_tag_chart(self):
        problems = get_solved_problems(self.handle)

        tag_count = count_tags(problems)
        
        top_tag = get_top_tag(tag_count)

        self.tag_stat.configure(
            text=top_tag.capitalize(),
            text_color="#60A5FA"
        )
        fig = create_tag_chart(tag_count)

        canvas = FigureCanvasTkAgg(fig, master=self.tags_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

   
    def toggle_sidebar(self):

        if self.sidebar_visible:
            self.sidebar.grid_remove()
            self.content.grid(row=1, column=0, columnspan=2, sticky="nsew")

            self.main.grid_columnconfigure(0, weight=1)
            self.main.grid_columnconfigure(1, weight=0)

            self.sidebar_visible = False

        else:
            self.sidebar.grid(row=1, column=0, sticky="ns")
            self.content.grid(row=1, column=1, sticky="nsew")

            self.main.grid_columnconfigure(0, weight=0)
            self.main.grid_columnconfigure(1, weight=1)

            self.sidebar_visible = True

    def toggle_problems(self):
        if self.problems_open:
            self.submenu.grid_remove()
            self.problems_btn.configure(text="📘 Problems ▼")
        else:
            self.submenu.grid()
            self.problems_btn.configure(text="📘 Problems ▲")

        self.problems_open = not self.problems_open


    def logout(self):
  
        self.main.destroy()

        from ui.login import LoginApp

        LoginApp(self.parent)
    def load_rating_chart(self):

        problems = get_solved_problems(self.handle)

        rating_count = count_ratings(problems)

        fig = create_rating_chart(rating_count)

        canvas = FigureCanvasTkAgg(fig, master=self.dist_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def load_rating_progress_chart(self):

        from api_codeforces import get_rating_history

        data = get_rating_history(self.handle)

        fig = create_rating_progress_chart(data)

        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
def count_tags(problems):
    tag_count = {}

    for p in problems:
        tags = p["tags"].split(", ")

        for tag in tags:
            if tag:
                tag_count[tag] = tag_count.get(tag, 0) + 1

    return tag_count


def count_ratings(problems):
    rating_count = {}

    for p in problems:
        rating = p.get("rating")

        try:
            rating = int(rating)
        except:
            continue

        bucket = (rating // 100) * 100
        rating_count[bucket] = rating_count.get(bucket, 0) + 1

    return dict(sorted(rating_count.items()))
def get_max_rating_bucket(rating_count):
    if not rating_count:
        return "N/A"

    max_count = max(rating_count.values())
    candidates = [rating for rating, count in rating_count.items() if count == max_count]
    return max(candidates)


import matplotlib.pyplot as plt

def create_tag_chart(tag_count):

    import matplotlib.pyplot as plt

  
    tag_count = dict(sorted(tag_count.items(), key=lambda x: x[1], reverse=True))

    labels = list(tag_count.keys())[:10]
    sizes = list(tag_count.values())[:10]

    colors = [
        "#3B82F6", "#06B6D4", "#8B5CF6", "#22C55E",
        "#F59E0B", "#EF4444", "#14B8A6", "#A855F7",
        "#0EA5E9", "#F97316"
    ]


    fig, ax = plt.subplots(figsize=(5, 4))

    fig.patch.set_facecolor("#121A2B")
    ax.set_facecolor("#121A2B")

    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct='%1.0f',
        startangle=90,
        textprops={'color': '#E5E7EB'}
    )

    centre_circle = plt.Circle((0, 0), 0.70, fc='#121A2B')
    fig.gca().add_artist(centre_circle)

    plt.setp(wedges, width=0.3)

  
    ax.legend(
        wedges,
        labels,
        title="Tags",
        loc="center left",
        bbox_to_anchor=(1.2, 0.5),
        frameon=False,
        labelcolor="#E5E7EB"
    )

    plt.subplots_adjust(left=0.1, right=0.9)

    plt.tight_layout()

    return fig

def create_rating_chart(rating_count):

    import matplotlib.pyplot as plt

    ratings = list(rating_count.keys())
    counts = list(rating_count.values())

    fig, ax = plt.subplots(figsize=(5, 4))

   
    fig.patch.set_facecolor("#121A2B")
    ax.set_facecolor("#121A2B")


    colors = []
    for r in ratings:
        if r < 1000:
            colors.append("#22C55E") 
        elif r < 1400:
            colors.append("#3B82F6")  
        elif r < 1800:
            colors.append("#A855F7") 
        elif r < 2200:
            colors.append("#F59E0B")  
        else:
            colors.append("#EF4444") 

    ax.bar(ratings, counts, color=colors, width=80)

  
    ax.tick_params(colors="#E5E7EB")
    ax.spines["bottom"].set_color("#334155")
    ax.spines["left"].set_color("#334155")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_xlabel("Rating", color="#94A3B8")
    ax.set_ylabel("Solved", color="#94A3B8")

    return fig
def create_rating_progress_chart(rating_data):

    import matplotlib.pyplot as plt
    from datetime import datetime

    if not rating_data:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        return fig

    dates = []
    ratings = []

    for entry in rating_data:
        dates.append(datetime.fromtimestamp(entry["ratingUpdateTimeSeconds"]))
        ratings.append(entry["newRating"])

    fig, ax = plt.subplots(figsize=(6, 3))

 
    fig.patch.set_facecolor("#121A2B")
    ax.set_facecolor("#121A2B")

   
    ax.axhspan(0, 1200, facecolor="#22C55E", alpha=0.15)  
    ax.axhspan(1200, 1400, facecolor="#3B82F6", alpha=0.15)
    ax.axhspan(1400, 1600, facecolor="#06B6D4", alpha=0.15)
    ax.axhspan(1600, 1900, facecolor="#8B5CF6", alpha=0.15)
    ax.axhspan(1900, 2100, facecolor="#F59E0B", alpha=0.15)
    ax.axhspan(2100, 3000, facecolor="#EF4444", alpha=0.15)

  
    ax.plot(
        dates,
        ratings,
        color="#FBBF24",  
        linewidth=2,
        marker="o",
        markersize=4
    )


    ax.tick_params(colors="#E5E7EB")
    ax.spines["bottom"].set_color("#334155")
    ax.spines["left"].set_color("#334155")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_xlabel("Date", color="#94A3B8")
    ax.set_ylabel("Rating", color="#94A3B8")

    plt.xticks(rotation=30)

    return fig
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

    return "#E5E7EB"

def get_top_tag(tag_count):
    if not tag_count:
        return "N/A"
    top_tag = max(tag_count, key=tag_count.get)
    return top_tag