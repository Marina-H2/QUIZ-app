import customtkinter as ctk

class StartScreenFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Background color light (taki light app lagay)
        self.configure(fg_color="#f5f5f5")

        # 1. Logo/App Name Area
        self.title_label = ctk.CTkLabel(
            self, 
            text="CAMPUS QUIZ SYSTEM", 
            font=("Helvetica", 35, "bold"),
            text_color="#1a1a1a"
        )
        self.title_label.pack(pady=(120, 10))

        self.subtitle = ctk.CTkLabel(
            self, 
            text="Powered by Python & SQLite", 
            font=("Helvetica", 14),
            text_color="gray"
        )
        self.subtitle.pack(pady=(0, 50))

        # 2. Selection Card
        self.card = ctk.CTkFrame(self, fg_color="white", corner_radius=20, width=500, height=250)
        self.card.pack(pady=10)
        self.card.pack_propagate(False)

        self.instruction = ctk.CTkLabel(self.card, text="Choose Your Role", font=("Helvetica", 18, "bold"))
        self.instruction.pack(pady=30)

        # 3. Buttons Frame
        btn_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        btn_frame.pack(pady=10)

        # Admin Button
        self.admin_btn = ctk.CTkButton(
            btn_frame, 
            text="ADMIN", 
            width=180, 
            height=50,
            font=("Helvetica", 14, "bold"),
            command=self.check_admin_entry
        )
        self.admin_btn.grid(row=0, column=0, padx=15)

        # Participant Button
        self.user_btn = ctk.CTkButton(
            btn_frame, 
            text="PARTICIPANT", 
            width=180, 
            height=50,
            fg_color="#27ae60",
            hover_color="#219150",
            font=("Helvetica", 14, "bold"),
            command=lambda: print("Participant section coming soon...")
        )
        self.user_btn.grid(row=0, column=1, padx=15)

    def check_admin_entry(self):
        if self.controller.db.is_first_run():
            # Agar default password '1234' hai, toh direct dashboard
            print("First run detected: Skipping login...")
            self.controller.show_frame("AdminDashboard")
        else:
            # Agar password change ho chuka hai, toh login screen
            self.controller.show_frame("AdminLoginFrame")