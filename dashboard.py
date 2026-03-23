import customtkinter as ctk
from admin.quiz_creator import QuizCreator

class AdminDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Professional Color Palette
        self.bg_color = "#F8F9FA"  # Very light grey
        self.sidebar_color = "#FFFFFF" # Pure white for sidebar
        self.primary_color = "#3B82F6" # Modern Blue
        
        self.configure(fg_color=self.bg_color)
        
        # Grid setup
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- MODERN SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=self.sidebar_color, border_width=1, border_color="#E5E7EB")
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # App Logo & Branding
        self.brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.brand_frame.pack(pady=40, padx=20, fill="x")
        
        self.logo_icon = ctk.CTkLabel(self.brand_frame, text="🎓", font=("Helvetica", 32))
        self.logo_icon.pack(side="left", padx=(10, 10))
        
        self.logo_text = ctk.CTkLabel(self.brand_frame, text="CAMPUS\nQUIZ", font=("Inter", 18, "bold"), text_color="#111827", justify="left")
        self.logo_text.pack(side="left")

        # Navigation Items
        self.nav_items = [
            ("Dashboard", "🏠"),
            ("Create Quiz", "➕"),
            ("Live Sessions", "📡"),
            ("Leaderboard", "🏆"),
            ("Settings", "⚙️")
        ]
        
        for text, icon in self.nav_items:
            btn = ctk.CTkButton(
                self.sidebar, 
                text=f"  {icon}  {text}", 
                anchor="w", 
                fg_color="transparent", 
                text_color="#4B5563",
                hover_color="#F3F4F6",
                height=45,
                font=("Inter", 14),
                command=lambda t=text: self.navigate_to(t)
            )
            btn.pack(fill="x", padx=15, pady=5)

        # Logout Button
        self.logout_btn = ctk.CTkButton(
            self.sidebar, text="LOGOUT", fg_color="transparent", text_color="#e74c3c",
            hover_color="#fee2e2", font=("Inter", 14, "bold"),
            command=lambda: controller.show_frame("StartScreenFrame")
        )
        self.logout_btn.pack(side="bottom", fill="x", padx=15, pady=20)

        # --- MAIN VIEWPORT (Right Side) ---
        self.viewport = ctk.CTkFrame(self, fg_color="transparent")
        self.viewport.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        
        # Start with Home View
        self.render_dashboard_overview()

    def navigate_to(self, page):
        # 1. Clear current viewport
        for widget in self.viewport.winfo_children():
            widget.destroy()
            
        # 2. Routing Logic
        if page == "Dashboard":
            self.render_dashboard_overview()
            
        elif page == "Create Quiz":
            # Load the QuizCreator Frame
            quiz_view = QuizCreator(self.viewport, self.controller)
            quiz_view.pack(fill="both", expand=True)
            
        elif page == "Settings":
            self.show_settings()
            
        else:
            # Placeholder for other pages
            ctk.CTkLabel(self.viewport, text=f"{page} Section Coming Soon", font=("Inter", 24)).pack(pady=100)

    def render_dashboard_overview(self):
        header = ctk.CTkLabel(self.viewport, text="Welcome Back, Admin", font=("Inter", 28, "bold"), text_color="#111827")
        header.pack(anchor="w", pady=(0, 20))
        
        stats_container = ctk.CTkFrame(self.viewport, fg_color="transparent")
        stats_container.pack(fill="x", pady=20)
        
        self.add_stat_card(stats_container, "Total Quizzes", "05", "#3B82F6", 0)
        self.add_stat_card(stats_container, "Active Participants", "120", "#10B981", 1)
        self.add_stat_card(stats_container, "Avg Score", "78%", "#F59E0B", 2)

    def add_stat_card(self, parent, title, value, color, col):
        card = ctk.CTkFrame(parent, width=220, height=120, corner_radius=12, fg_color="white", border_width=1, border_color="#E5E7EB")
        card.grid(row=0, column=col, padx=(0, 20))
        card.pack_propagate(False)
        
        ctk.CTkLabel(card, text=title, font=("Inter", 13), text_color="#6B7280").pack(pady=(20, 5), padx=20, anchor="w")
        ctk.CTkLabel(card, text=value, font=("Inter", 28, "bold"), text_color=color).pack(padx=20, anchor="w")

    def show_settings(self):
        header = ctk.CTkLabel(self.viewport, text="Account Settings", font=("Inter", 28, "bold"), text_color="#111827")
        header.pack(anchor="w", pady=(0, 20))
        
        settings_card = ctk.CTkFrame(self.viewport, fg_color="white", corner_radius=12, border_width=1, border_color="#E5E7EB")
        settings_card.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(settings_card, text="Update Admin Credentials", font=("Inter", 16, "bold")).pack(pady=20)
        
        user_entry = ctk.CTkEntry(settings_card, placeholder_text="New Username", width=350, height=40)
        user_entry.pack(pady=10)
        
        pass_entry = ctk.CTkEntry(settings_card, placeholder_text="New Password", width=350, height=40, show="*")
        pass_entry.pack(pady=10)
        
        update_btn = ctk.CTkButton(settings_card, text="Save Changes", width=350, height=40, fg_color=self.primary_color)
        update_btn.pack(pady=30)