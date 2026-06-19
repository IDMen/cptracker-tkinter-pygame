import customtkinter as ctk
from PIL import Image
from ui.dashboard import Dashboard
from api_codeforces import check_handle_exists
class LoginApp:

    def __init__(self, app=None):
        ctk.set_appearance_mode("dark")

        if app is None:
            self.app = ctk.CTk()
            self.app.geometry("1000x500")
            self.app.title("CP Tracker")
            self.app.configure(fg_color="#0F172A")
        else:
            self.app = app

        self.create_ui()

    def create_ui(self):

        self.app.grid_rowconfigure(0, weight=1)
        self.app.grid_columnconfigure(0, weight=1)
        self.app.grid_columnconfigure(1, weight=2)

        self.logo_image = ctk.CTkImage(
            Image.open("assets/logo_Cp_tracker.png"),
            size=(320, 320)
        )

        self.logo = ctk.CTkLabel(self.app, image=self.logo_image, text="")
        self.logo.grid(row=0, column=0)

        self.right_frame = ctk.CTkFrame(
            self.app,
            fg_color="#111827",
            corner_radius=20
        )
        self.right_frame.grid(row=0, column=1, sticky="nsew", padx=40, pady=40)
        self.right_frame.grid_columnconfigure(0, weight=1)

        self.welcome = ctk.CTkLabel(
            self.right_frame,
            text="Welcome to CP Tracker",
            font=("Arial", 30, "bold"),
            text_color="#FFFFFF"
        )
        self.welcome.grid(row=0, column=0, pady=(20,10))

        self.desc = ctk.CTkLabel(
            self.right_frame,
            text="Track your competitive programming journey,\nanalyze your progress and improve your skills.",
            font=("Arial", 14),
            text_color="#CBD5F5",
            justify="center"
        )
        self.desc.grid(row=1, column=0, pady=(0,20))

        self.discover_btn = ctk.CTkButton(
            self.right_frame,
            text="Discover",
            command=self.show_input,
            fg_color="#3B82F6",
            hover_color="#2563EB",
            height=50,
            corner_radius=12,
            width=220
        )
        self.discover_btn.grid(row=2, column=0, pady=20)

        self.username_entry = ctk.CTkEntry(
            self.right_frame,
            placeholder_text="Enter your Codeforces username",
            height=50,
            corner_radius=12,
            fg_color="#1F2937",
            border_color="#3B82F6",
            border_width=1
        )

        self.access_btn = ctk.CTkButton(
            self.right_frame,
            text="Access Profile",
            command=self.access_profile,
            fg_color="#06B6D4",
            hover_color="#0891B2",
            height=50,
            corner_radius=12,
            width=250
        )

        self.result_label = ctk.CTkLabel(self.right_frame, text="")
        self.result_label.grid(row=5, column=0, pady=10)

    def show_input(self):
        self.discover_btn.grid_remove()

        self.username_entry.grid(row=2, column=0, padx=80, pady=10, sticky="ew")
        self.access_btn.grid(row=3, column=0, pady=10)


    def access_profile(self):
        name = self.username_entry.get().strip()

        if name == "":
            self.result_label.configure(
                text="⚠ Please enter username",
                text_color="red"
            )
            return
        exists = check_handle_exists(name)
        if not exists:
            self.result_label.configure(
                text="❌ Handle does not exist. Try again.",
                text_color="red"
            )
            return
        
        self.result_label.configure(text="")

        for widget in self.app.winfo_children():
            widget.destroy()

        Dashboard(self.app, name)
   
    def run(self):
        self.app.mainloop()