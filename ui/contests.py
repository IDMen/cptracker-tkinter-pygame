import customtkinter as ctk
import requests
import datetime

def get_upcoming_contests():
    url = "https://codeforces.com/api/contest.list"

    try:
        response = requests.get(url)
        data = response.json()
        if data["status"] == "OK":
            contests = data["result"]
            upcoming = [c for c in contests if c["phase"] == "BEFORE"]

            return upcoming[:20]

    except Exception as e:
        print("Contest API error:", e)

    return []

class ContestsPage:
    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        self.build_ui()
        self.load_contests()
        self.load_history()
        
    def build_ui(self):
        BG = "#0B1220"
        CARD = "#121A2B"
        TEXT = "#E2E8F0"
        SUB = "#94A3B8"

        self.main = ctk.CTkFrame(self.parent, fg_color=BG)
        self.main.pack(fill="both", expand=True)

        container = ctk.CTkFrame(self.main, fg_color=CARD, corner_radius=15)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            container,
            text="📅 Upcoming Contests",
            font=("Arial", 20, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=15)

        self.scroll_frame = ctk.CTkScrollableFrame(
            container,
            fg_color="transparent"
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
   
        ctk.CTkLabel(
            container,
            text="🏆 My Contests",
            font=("Arial", 18, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=(20,5))

       
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(anchor="e", padx=20)

        
        ctk.CTkButton(btn_frame, text="➕ Add Contest", command=self.open_add_popup).pack(side="right")

        self.history_frame = ctk.CTkScrollableFrame(
            container,
            fg_color="transparent"
        )
        self.history_frame.pack(fill="x", padx=20, pady=10)
        
        
    def load_history(self):

        from db.database import connect

        for w in self.history_frame.winfo_children():
            w.destroy()

        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM contest_history WHERE username=%s", (self.username,))
        data = cursor.fetchall()
        conn.close()

        headers = ["#", "Contest", "Rank", "Organization", ""]
        col_weights = [1, 6, 2, 2, 2]
        
        for i, w in enumerate(col_weights):
            self.history_frame.grid_columnconfigure(i, weight=w)

        for col, h in enumerate(headers):
            ctk.CTkLabel(
                self.history_frame,
                text=h,
                text_color="#94A3B8",
                font=("Arial", 12, "bold")
            ).grid(row=0, column=col, padx=10, pady=8, sticky="w")

       
        for i, row in enumerate(data, start=1):

            ctk.CTkLabel(
                self.history_frame,
                text=str(i),
                text_color="#E2E8F0"
            ).grid(row=i, column=0, padx=15, pady=6, sticky="w")

            ctk.CTkLabel(
                self.history_frame,
                text=row[2],
                text_color="#E2E8F0"
            ).grid(row=i, column=1, padx=15, pady=6, sticky="w")

            ctk.CTkLabel(
                self.history_frame,
                text=f"{row[3]}/{row[4]}",
                text_color="#E2E8F0"
            ).grid(row=i, column=2, padx=15, pady=6, sticky="w")

            ctk.CTkLabel(
                self.history_frame,
                text=row[5],
                text_color="#E2E8F0"
            ).grid(row=i, column=3, padx=15, pady=6, sticky="w")

         
            actions = ctk.CTkFrame(self.history_frame, fg_color="transparent")
            actions.grid(row=i, column=4, padx=15, sticky="w")

            ctk.CTkButton(
                actions,
                text="✏",
                width=30,
                fg_color="#1E293B",
                hover_color="#334155",
                command=lambda r=row: self.open_edit_popup(r)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions,
                text="❌",
                width=30,
                fg_color="#7F1D1D",
                hover_color="#991B1B",
                command=lambda id=row[0]: self.confirm_delete(id)
            ).pack(side="left", padx=2)
                
    def open_edit_popup(self, row):

        win = ctk.CTkToplevel(self.main)

        name = ctk.CTkEntry(win)
        name.insert(0, row[2])
        name.pack(pady=10)

        rank = ctk.CTkEntry(win)
        rank.insert(0, row[3])
        rank.pack(pady=10)

        total = ctk.CTkEntry(win)
        total.insert(0, row[4])
        total.pack(pady=10)

        organization = ctk.CTkEntry(win)
        organization.insert(0, row[5])
        organization.pack(pady=10)

        def update():
            from db.database import connect
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("""
            UPDATE contest_history
            SET contest_name=%s, rank=%s, total=%s, organization=%s
            WHERE id=%s
            """, (
                name.get(),
                rank.get(),
                total.get(),
                organization.get(),
                row[0]
            ))

            conn.commit()
            conn.close()

            win.destroy()
            self.load_history()

        ctk.CTkButton(win, text="Save", command=update).pack()
    
    def confirm_delete(self, cid):

        win = ctk.CTkToplevel(self.main)

        ctk.CTkLabel(win, text="Delete this contest?").pack(pady=10)

        def yes():
            from db.database import connect
            conn = connect()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM contest_history WHERE id=%s", (cid,))
            conn.commit()
            conn.close()

            win.destroy()
            self.load_history()

        ctk.CTkButton(win, text="Yes", command=yes).pack(side="left", padx=10)
        ctk.CTkButton(win, text="Cancel", command=win.destroy).pack(side="right", padx=10)
        
        
    
    
    
    
    def open_add_popup(self):

        win = ctk.CTkToplevel(self.main)
        win.title("Add Contest")
        win.geometry("400x350")
        win.configure(fg_color="#0B1220")

        win.lift()
        win.attributes("-topmost", True)
        win.after(100, lambda: win.attributes("-topmost", False))
        win.focus_force()
        win.grab_set()

     
        card = ctk.CTkFrame(win, fg_color="#121A2B", corner_radius=15)
        card.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(
            card,
            text="Add Contest",
            font=("Arial", 18, "bold"),
            text_color="#E2E8F0"
        ).pack(pady=(10,15))

      
        name = ctk.CTkEntry(card, placeholder_text="Contest name", width=280)
        name.pack(pady=8)

        rank = ctk.CTkEntry(card, placeholder_text="Rank", width=280)
        rank.pack(pady=8)

        total = ctk.CTkEntry(card, placeholder_text="Total participants", width=280)
        total.pack(pady=8)

        organization = ctk.CTkEntry(card, placeholder_text="Organization", width=280)
        organization.pack(pady=8)

       
        def save():
            from db.database import connect
            name_val = name.get().strip()
            rank_val = rank.get().strip()
            total_val = total.get().strip()
            org_val = organization.get().strip()

           
            if not name_val or not rank_val or not total_val or not org_val:
                return

            if not rank_val.isdigit() or not total_val.isdigit():
                return

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("""
            INSERT INTO contest_history (username, contest_name, rank, total, organization)
            VALUES (%s,%s,%s,%s,%s)
            """, (
                self.username,
                name_val,
                int(rank_val),
                int(total_val),
                org_val
            ))

            conn.commit()
            conn.close()

            win.destroy()
            self.load_history()

       
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(pady=15)

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=120,
            fg_color="#1E293B",
            command=win.destroy
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="Save",
            width=120,
            fg_color="#2563EB",
            command=save
        ).pack(side="left", padx=5)
    def delete_contest(self, cid):
        from db.database import connect
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM contest_history WHERE id=%s", (cid,))
        conn.commit()
        conn.close()
        self.load_history()
        
    def export_csv(self):

        import csv
        from tkinter import filedialog
        from db.database import connect
        conn = connect()
        cursor = conn.cursor()

        cursor.execute("SELECT contest_name, rank, total, platform FROM contest_history WHERE username=%s", ("yossrammar",))
        data = cursor.fetchall()
        conn.close()

        file = filedialog.asksaveasfilename(defaultextension=".csv")

        if not file:
            return

        with open(file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Contest", "Rank", "Total", "Platform"])
            writer.writerows(data)
    
    def format_countdown(self, seconds):
        if seconds <= 0:
            return "Started"

        days = seconds // 86400

      
        if days >= 1:
            return f"{days} day{'s' if days > 1 else ''}"

       
        hours = (seconds % 86400) // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        return f"{hours:02}:{minutes:02}:{secs:02}"

    def update_countdowns(self):
        import time

        
        if not self.parent.winfo_exists():
            return

        now = int(time.time())

        for contest, label in self.countdown_items:
            remaining = contest["startTimeSeconds"] - now
            text = self.format_countdown(remaining)

           
            if remaining < 3600:
                color = "#EF4444"   
            elif remaining < 86400:
                color = "#F59E0B"   
            else:
                color = "#22C55E"   

           
            if label.winfo_exists():
                label.configure(text=text, text_color=color)

        self.parent.after(1000, self.update_countdowns)
  
    def load_contests(self):
        contests = get_upcoming_contests()
        self.countdown_items = []
       
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        headers = ["#", "Contest", "Start time", "Duration", "Phase", "Countdown"]
        col_weights = [1, 5, 2, 2, 1, 2]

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

       
        for row_i, contest in enumerate(contests, start=1):

          
            start_time = datetime.datetime.fromtimestamp(
                contest["startTimeSeconds"]
            ).strftime("%b/%d/%Y %H:%M")

            duration_sec = contest["durationSeconds"]
            hours = duration_sec // 3600
            minutes = (duration_sec % 3600) // 60
            duration = f"{hours:02}:{minutes:02}"
            phase = contest["phase"]
            import time

            now = int(time.time())
            remaining = contest["startTimeSeconds"] - now

            countdown = self.format_countdown(remaining)
            values = [
                str(row_i),
                contest["name"],
                start_time,
                duration,
                phase,
                countdown
            ]
            for col_i, value in enumerate(values):

                if col_i == 4:
                    if phase == "BEFORE":
                        color = "#22C55E"
                    elif phase == "CODING":
                        color = "#3B82F6"
                    else:
                        color = "#EF4444"
                elif col_i == 5:
                    countdown_label = ctk.CTkLabel(
                        self.scroll_frame,
                        text=value,
                        text_color="#22C55E",
                        anchor="w"
                    )
                    countdown_label.grid(row=row_i, column=col_i, padx=10, pady=5, sticky="w")
                    self.countdown_items.append((contest, countdown_label))
                    continue
                else:
                    color = "#E2E8F0"
                ctk.CTkLabel(
                    self.scroll_frame,
                    text=value,
                    text_color=color,
                    anchor="w"
                ).grid(row=row_i, column=col_i, padx=10, pady=5, sticky="w")
        self.update_countdowns()