import customtkinter as ctk
from tkinter import messagebox

class AdminLoginFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Layout styling
        self.configure(fg_color="#f0f2f5") # Light grey background

        # Back Button
        back_btn = ctk.CTkButton(self, text="← Back", width=80, fg_color="transparent", 
                                 text_color="black", command=lambda: controller.show_frame("StartScreenFrame"))
        back_btn.pack(anchor="nw", padx=20, pady=20)

        # Login Card
        card = ctk.CTkFrame(self, width=400, height=450, corner_radius=15, fg_color="white")
        card.pack(pady=20)
        card.pack_propagate(False)

        ctk.CTkLabel(card, text="Admin Portal", font=("Helvetica", 28, "bold")).pack(pady=(40, 20))

        self.user_entry = ctk.CTkEntry(card, placeholder_text="Username", width=300, height=45)
        self.user_entry.pack(pady=15)

        self.pass_entry = ctk.CTkEntry(card, placeholder_text="Password", width=300, height=45, show="*")
        self.pass_entry.pack(pady=15)

        login_btn = ctk.CTkButton(card, text="Login", width=300, height=45, command=self.verify_login)
        login_btn.pack(pady=30)

    def verify_login(self):
        u = self.user_entry.get()
        p = self.pass_entry.get()
        
        # Database check
        conn = self.controller.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admins WHERE username=? AND password=?", (u, p))
        row = cursor.fetchone()
        conn.close()

        if row:
            self.controller.show_frame("AdminDashboard")
        else:
            messagebox.showerror("Error", "Invalid Admin Credentials")