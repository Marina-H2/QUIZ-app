import customtkinter as ctk
import os
from db_manager import DatabaseManager
from admin.quiz_creator import QuizCreator

# Modules import kar rahe hain (Folders se)
from ui_start import StartScreenFrame
from admin.login import AdminLoginFrame
from admin.dashboard import AdminDashboard

class CampusQuizApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. Basic Settings
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Campus Quiz System")
        self.geometry("1000x650")

        # 2. Database Initialize
        if not os.path.exists('database'):
            os.makedirs('database')
        self.db = DatabaseManager()

        # 3. Main Container (Yahan saare frames load honge)
        self.container = ctk.CTkFrame(self)
        self.container.pack(side="top", fill="both", expand=True)
        
        # Grid settings taaki screens ek ke upar ek sahi se baithein
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # 4. Frames Dictionary
        self.frames = {}

        # 5. LOOP: Saare frames ko register karna
        for F in (StartScreenFrame, AdminLoginFrame, AdminDashboard):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            # Sab frames ko same position par grid karna
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("StartScreenFrame")

    def show_frame(self, page_name):
        """Ye function kisi bhi screen ko samne lane ke liye use hota hai"""
        frame = self.frames[page_name]
        frame.tkraise() # Isse frame front par aa jata hai

if __name__ == "__main__":
    app = CampusQuizApp()
    app.mainloop()