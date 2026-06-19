import customtkinter as ctk
from db.database import connect
import webbrowser
import csv
from tkinter import filedialog

TAGS = [
  "2-sat","binary search","bitmasks","brute force",
  "chinese remainder theorem","combinatorics","communication",
  "constructive algorithms","data structures","dfs and similar",
  "divide and conquer","dp","dsu","expression parsing","fft",
  "flows","games","geometry","graph matchings","graphs",
  "greedy","hashing","implementation","interactive","math",
  "matrices","meet-in-the-middle","number theory",
  "probabilities","schedules","shortest paths","sortings",
  "string suffix structures","strings","ternary search",
  "trees","two pointers"
]

RATINGS = [
  800,900,1000,1100,1200,1300,1400,1500,
  1600,1700,1800,1900,2000,2100,2200,
  2300,2400,2500,2600,2700,2800,2900,
  3000,3100,3200,3300,3400,3500
]


class TodoPage:

    def __init__(self, parent, username):
        self.parent = parent
        self.username = username

        self.BG = "#0B1220"
        self.CARD = "#121A2B"
        self.HOVER = "#1E293B"
        self.TEXT = "#E2E8F0"
        self.SUB = "#94A3B8"

        self.frame = ctk.CTkFrame(parent, fg_color=self.BG)
        self.frame.pack(fill="both", expand=True)

        self.build_ui()
        self.load_data()

    def build_ui(self):

        top = ctk.CTkFrame(self.frame, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            top,
            text="📂 Problems Todo",
            font=("Arial", 26, "bold"),
            text_color=self.TEXT
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            top,
            text="0 Problems",
            text_color=self.SUB
        )
        self.count_label.pack(side="left", padx=20)

        btn_frame = ctk.CTkFrame(top, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame,
            text="📥 Export CSV",
            command=self.export_csv
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="➕ Add Problem",
            command=self.open_add_popup
        ).pack(side="right")

        container = ctk.CTkFrame(self.frame, fg_color=self.CARD, corner_radius=15)
        container.pack(fill="both", expand=True, padx=20, pady=10)

        header = ctk.CTkFrame(container, fg_color="#0F172A")
        header.pack(fill="x")
        headers = [
            ("Title", 180),
            ("Contest", 80),
            ("Index", 60),
            ("Tags", 250),
            ("Rating", 80),  
            ("Link", 100),
            ("Action", 100)
        ]

        for h, w in headers:
            ctk.CTkLabel(
                header,
                text=h,
                width=w,
                anchor="w",
                text_color=self.SUB
            ).pack(side="left", padx=5, pady=5)

        self.table = ctk.CTkScrollableFrame(container, fg_color="transparent")
        self.table.pack(fill="both", expand=True)

    def load_data(self):

        for w in self.table.winfo_children():
            w.destroy()

        conn = connect()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM todo WHERE username=%s", (self.username,))
        data = cursor.fetchall()

        conn.close()

        self.count_label.configure(text=f"{len(data)} Problems")

        for row in data:
            self.display_row(row)


    def export_csv(self):
        conn = connect()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT title, contest, index_letter, tag, problem_link, rating FROM todo WHERE username=%s",
            (self.username,)
        )

        data = cursor.fetchall()
        conn.close()

        if not data:
            self.popup("Info", "No data to export!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Save CSV"
        )

        if not file_path:
            return

        with open(file_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

  
            writer.writerow(["Title", "Contest", "Index", "Tags", "Link", "Rating"])

  
            for row in data:
                writer.writerow(row)

        self.popup("Success", "CSV exported successfully!")
    
    def display_row(self, row):

        r = ctk.CTkFrame(self.table, fg_color=self.HOVER)
        r.pack(fill="x", pady=2, padx=5)

    
        w_title = 180
        w_contest = 80
        w_index = 60
        w_tags = 250
        w_rating = 80 
        w_link = 100

       
        ctk.CTkLabel(r, text=row[2], width=w_title, anchor="w", text_color=self.TEXT)\
            .pack(side="left", padx=5)

        ctk.CTkLabel(r, text=row[3], width=w_contest, anchor="w", text_color=self.TEXT)\
            .pack(side="left", padx=5)

        ctk.CTkLabel(r, text=row[4], width=w_index, anchor="w", text_color=self.TEXT)\
            .pack(side="left", padx=5)

        ctk.CTkLabel(r, text=row[5], width=w_tags, anchor="w", text_color=self.TEXT)\
            .pack(side="left", padx=5)
            
        ctk.CTkLabel(r, text=row[7], width=w_rating, anchor="w", text_color=self.TEXT)\
            .pack(side="left", padx=5)

        
        ctk.CTkButton(
            r,
            text="🔗 Open",
            width=w_link,
            fg_color=self.HOVER,
            command=lambda url=row[6]: webbrowser.open(url)
        ).pack(side="left", padx=5)

        
        actions = ctk.CTkFrame(r, fg_color="transparent")
        actions.pack(side="right", padx=5)

        ctk.CTkButton(
            actions,
            text="✏",
            width=40,
            fg_color=self.HOVER,
            command=lambda: self.open_edit_popup(row)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            actions,
            text="❌",
            width=40,
            fg_color="#7F1D1D",
            command=lambda: self.confirm_delete(row[0])
        ).pack(side="left", padx=2)
    
    def fix_popup(self, win):
        win.lift()
        win.attributes("-topmost", True)
        win.after(100, lambda: win.attributes("-topmost", False))
        win.focus()
        win.grab_set()

    def open_add_popup(self):

        win = ctk.CTkToplevel(self.frame)
        win.title("Add Problem")
        win.geometry("400x650")
        win.configure(fg_color=self.CARD)

        self.fix_popup(win)

        title = ctk.CTkEntry(win, placeholder_text="Title")
        title.pack(pady=10)

        contest = ctk.CTkEntry(win, placeholder_text="Contest (number)")
        contest.pack(pady=10)

        index = ctk.CTkEntry(win, placeholder_text="Index (A,B...)")
        index.pack(pady=10)

        link = ctk.CTkEntry(win, placeholder_text="Problem Link")
        link.pack(pady=10)

        rating = ctk.CTkOptionMenu(win, values=[str(r) for r in RATINGS])
        rating.pack(pady=10)

       
        selected_tags = []

        tag_display = ctk.CTkLabel(win, text="Selected: none", text_color=self.SUB)
        tag_display.pack(pady=5)

        tag_frame = ctk.CTkScrollableFrame(win, height=150)
        tag_frame.pack(pady=10, fill="x")

        def toggle_tag(t):
            if t in selected_tags:
                selected_tags.remove(t)
            else:
                selected_tags.append(t)

            txt = ", ".join(selected_tags) if selected_tags else "none"
            tag_display.configure(text=f"Selected: {txt}")

        for t in TAGS:
            ctk.CTkButton(
                tag_frame,
                text=t,
                fg_color=self.HOVER,
                command=lambda tag=t: toggle_tag(tag)
            ).pack(fill="x", pady=2)

        def save():
            title_val = title.get().strip()
            contest_val = contest.get().strip()
            index_val = index.get().strip()
            link_val = link.get().strip()
            tags = ",".join(selected_tags)
            rating_val = rating.get()

            if not title_val or not contest_val or not index_val or not tags or not link_val or not rating_val:
                self.popup("Error", "All fields are required!")
                return

            if not contest_val.isdigit():
                self.popup("Error", "Contest must be a number!")
                return

            if not index_val.isalpha():
                self.popup("Error", "Index must be letters!")
                return

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM todo 
                WHERE title=%s AND contest=%s AND username=%s
            """, (title_val, contest_val, self.username))

            if cursor.fetchone():
                self.popup("Error", "Problem already added!")
                conn.close()
                return

            cursor.execute("""
                INSERT INTO todo (username, title, contest, index_letter, tag, problem_link, rating)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
            """, (
                self.username,
                title_val,
                contest_val,
                index_val,
                tags,
                link_val,
                rating_val
            ))

            conn.commit()
            conn.close()

            self.popup("Success", "Problem added!")
            win.destroy()
            self.load_data()

        ctk.CTkButton(win, text="Save", command=save).pack(pady=10)
        ctk.CTkButton(win, text="Cancel", command=win.destroy).pack()

    def open_edit_popup(self, row):

        win = ctk.CTkToplevel(self.frame)
        win.title("Edit Problem")
        win.geometry("400x650") 
        win.configure(fg_color=self.CARD)

        self.fix_popup(win)

        title = ctk.CTkEntry(win)
        title.insert(0, row[2])
        title.pack(pady=10)

        contest = ctk.CTkEntry(win)
        contest.insert(0, row[3])
        contest.pack(pady=10)

        index = ctk.CTkEntry(win)
        index.insert(0, row[4])
        index.pack(pady=10)

        link = ctk.CTkEntry(win)
        link.insert(0, row[6])
        link.pack(pady=10)

        rating = ctk.CTkOptionMenu(win, values=[str(r) for r in RATINGS])
        rating.set(str(row[7]))
        rating.pack(pady=10)

       
        selected_tags = row[5].split(",") if row[5] else []

        tag_display = ctk.CTkLabel(win, text="", text_color=self.SUB)
        tag_display.pack(pady=5)

        tag_frame = ctk.CTkScrollableFrame(win, height=150)
        tag_frame.pack(pady=10, fill="x")

        def update_display():
            txt = ", ".join(selected_tags) if selected_tags else "none"
            tag_display.configure(text=f"Selected: {txt}")

        def toggle_tag(t):
            if t in selected_tags:
                selected_tags.remove(t)
            else:
                selected_tags.append(t)
            update_display()

        for t in TAGS:
            ctk.CTkButton(
                tag_frame,
                text=t,
                fg_color=self.HOVER,
                command=lambda tag=t: toggle_tag(tag)
            ).pack(fill="x", pady=2)

        update_display()

        
        def update():
            title_val = title.get().strip()
            contest_val = contest.get().strip()
            index_val = index.get().strip()
            tags = ",".join(selected_tags)
            link_val = link.get().strip()
            rating_val = rating.get()

            if not title_val or not contest_val or not index_val or not tags or not link_val or not rating_val:
                self.popup("Error", "All fields are required!")
                return

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE todo
                SET title=%s, contest=%s, index_letter=%s, tag=%s, problem_link=%s, rating=%s
                WHERE id=%s
            """, (
                title_val,
                contest_val,
                index_val,
                tags,
                link_val,
                rating_val,
                row[0]
            ))

            conn.commit()
            conn.close()

            self.popup("Updated", "Saved successfully!")
            win.destroy()
            self.load_data()

        ctk.CTkButton(win, text="Save", command=update).pack(pady=10)
        ctk.CTkButton(win, text="Discard", command=win.destroy).pack()
   
    def confirm_delete(self, pid):

        win = ctk.CTkToplevel(self.frame)
        win.title("Confirm Delete")
        win.geometry("300x150")
        win.configure(fg_color=self.CARD)

        self.fix_popup(win)

        ctk.CTkLabel(
            win,
            text="Delete this problem?",
            text_color=self.TEXT
        ).pack(pady=20)

        def yes():
            conn = connect()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM todo WHERE id=%s", (pid,))
            conn.commit()
            conn.close()
            win.destroy()
            self.load_data()

        ctk.CTkButton(win, text="Yes", command=yes).pack(side="left", padx=20)
        ctk.CTkButton(win, text="Cancel", command=win.destroy).pack(side="right", padx=20)

    def popup(self, title, msg):

        win = ctk.CTkToplevel(self.frame)
        win.title(title)
        win.geometry("300x150")
        win.configure(fg_color=self.CARD)

        self.fix_popup(win)

        ctk.CTkLabel(win, text=msg, text_color=self.TEXT).pack(pady=20)
        ctk.CTkButton(win, text="OK", command=win.destroy).pack()