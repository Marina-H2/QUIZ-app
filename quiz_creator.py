import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

# Optional imports for file parsing – we'll handle missing ones gracefully
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False

try:
    from PIL import Image
    import pytesseract
    OCR_SUPPORT = True
except ImportError:
    OCR_SUPPORT = False

class QuizCreator(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="#F0F2F5")

        # Data State
        self.quiz_data = {
            "category": "",
            "rounds": [{"name": "Round 1", "timer": "30", "questions": []}] 
        }
        self.round_count = 1

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=30, pady=30)

        self.show_step_1()

    def clear_screen(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def create_header(self, title, subtitle, show_back=False, back_cmd=None):
        header_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        if show_back:
            ctk.CTkButton(header_frame, text="← Back", width=70, height=30, fg_color="#6B7280", command=back_cmd).pack(side="left", padx=(0, 20))
        text_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        text_frame.pack(side="left")
        ctk.CTkLabel(text_frame, text=title, font=("Inter", 26, "bold"), text_color="#1F2937").pack(anchor="w")
        ctk.CTkLabel(text_frame, text=subtitle, font=("Inter", 14), text_color="#6B7280").pack(anchor="w")

    # --- STEP 1: CATEGORY (with custom input) ---
    def show_step_1(self):
        self.clear_screen()
        self.create_header("Quiz Topic", "Select the main subject for your quiz")
        grid = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", height=350)
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure((0,1,2,3), weight=1)
        
        cats = ["Mathematics", "Physics", "Chemistry", "Biology", "CS", "English", "General"]
        for i, cat in enumerate(cats):
            btn = ctk.CTkButton(grid, text=cat, height=100, corner_radius=15, fg_color="white", 
                                text_color="#1F2937", border_width=1, border_color="#E5E7EB",
                                hover_color="#EEF2FF", font=("Inter", 14, "bold"),
                                command=lambda c=cat: self.start_config(c))
            btn.grid(row=i//4, column=i%4, padx=10, pady=10, sticky="ew")

        # Custom category input
        custom_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        custom_frame.pack(fill="x", pady=20)
        ctk.CTkLabel(custom_frame, text="Or enter custom topic:", font=("Inter", 14), text_color="#4B5563").pack(anchor="w")
        self.custom_entry = ctk.CTkEntry(custom_frame, placeholder_text="e.g. Artificial Intelligence", height=40)
        self.custom_entry.pack(side="left", fill="x", expand=True, padx=(0,10))
        ctk.CTkButton(custom_frame, text="Add Custom", fg_color="#6366F1", height=40, width=120,
                      command=lambda: self.start_config(self.custom_entry.get())).pack(side="right")

    def start_config(self, cat):
        if not cat.strip():
            messagebox.showwarning("Empty", "Please enter a category name.")
            return
        self.quiz_data["category"] = cat.strip()
        self.show_rounds_manager()

    # --- STEP 2: ROUNDS MANAGER ---
    def show_rounds_manager(self):
        self.clear_screen()
        self.create_header(f"Configure Rounds", f"Topic: {self.quiz_data['category']}", True, self.show_step_1)

        # Main Control Card 
        control_card = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=20, border_width=1, border_color="#E5E7EB")
        control_card.pack(fill="x", padx=10, pady=10)

                # Left Side: Counter (+ / -)
        counter_frame = ctk.CTkFrame(control_card, fg_color="transparent")
        counter_frame.pack(side="left", padx=30, pady=20)
        
        ctk.CTkLabel(counter_frame, text="Total Rounds", font=("Inter", 14, "bold")).pack()
        
        stepper_f = ctk.CTkFrame(counter_frame, fg_color="transparent")
        stepper_f.pack(pady=10)
        
        ctk.CTkButton(stepper_f, text="-", width=40, height=40, corner_radius=10, fg_color="#F3F4F6", 
                      text_color="black", font=("Inter", 20), command=self.remove_round).pack(side="left", padx=5)
        
        self.round_label = ctk.CTkLabel(stepper_f, text=str(self.round_count), font=("Inter", 24, "bold"), width=50)
        self.round_label.pack(side="left", padx=10)
        
        ctk.CTkButton(stepper_f, text="+", width=40, height=40, corner_radius=10, fg_color="#6366F1", 
                      font=("Inter", 20), command=self.add_round).pack(side="left", padx=5)

        # Right Side: Global Timer Setting
        timer_settings = ctk.CTkFrame(control_card, fg_color="transparent")
        timer_settings.pack(side="right", padx=30)
        ctk.CTkLabel(timer_settings, text="Default Timer (s)", font=("Inter", 14, "bold")).pack()
        self.global_timer_ent = ctk.CTkEntry(timer_settings, width=80, placeholder_text="30", justify="center")
        self.global_timer_ent.pack(pady=10)

        # --- Dynamic Rounds List ---
        ctk.CTkLabel(self.main_container, text="Name Your Rounds & Add Content", font=("Inter", 15, "bold"), text_color="#4B5563").pack(anchor="w", padx=15, pady=(20, 5))
        
        self.rounds_scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", height=250)  # reduced height to make room for new button
        self.rounds_scroll.pack(fill="both", expand=True, padx=10)
        
        self.refresh_rounds_list()

        # New row with two buttons
        button_row = ctk.CTkFrame(self.main_container, fg_color="transparent")
        button_row.pack(fill="x", pady=(10, 20))

        ctk.CTkButton(button_row, text="📋 View All Questions", fg_color="#4F46E5", height=40,
                    font=("Inter", 13, "bold"), command=self.show_all_questions).pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(button_row, text="Finish & Preview Full Quiz 🔍", fg_color="#10B981", height=40,
                    font=("Inter", 13, "bold"), command=self.show_final_preview).pack(side="right", padx=5, expand=True, fill="x")

    def show_all_questions(self):
        self.clear_screen()
        self.create_header("All Questions", "Overview of every question in the quiz", True, self.show_rounds_manager)

        scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", height=500)
        scroll.pack(fill="both", expand=True, padx=10)

        for rd in self.quiz_data["rounds"]:
            if not rd["questions"]:
                continue  # skip rounds with no questions
            # Round header
            ctk.CTkLabel(scroll, text=f"📍 {rd['name']}  (Default timer: {rd['timer']}s)", 
                        font=("Inter", 18, "bold"), text_color="#6366F1").pack(anchor="w", pady=(15,5))
            
            for q in rd["questions"]:
                card = ctk.CTkFrame(scroll, fg_color="white", corner_radius=10, border_width=1, border_color="#E5E7EB")
                card.pack(fill="x", pady=2, padx=10)
                
                # Question line
                q_label = ctk.CTkLabel(card, text=f"Q: {q['question'][:80]}..." if len(q['question'])>80 else f"Q: {q['question']}", 
                                        font=("Inter", 12), anchor="w", justify="left")
                q_label.pack(side="left", padx=15, pady=10, fill="x", expand=True)
                
                # Timer badge
                ctk.CTkLabel(card, text=f"⏱️ {q['timer']}s", text_color="#10B981", font=("Inter", 12, "bold")).pack(side="right", padx=15)
                
                # Optional: show number of options
                opt_count = len([o for o in q['options'] if o.strip()])
                ctk.CTkLabel(card, text=f"{opt_count} opts", text_color="#6B7280", font=("Inter", 11)).pack(side="right", padx=5)

        if not any(rd["questions"] for rd in self.quiz_data["rounds"]):
            ctk.CTkLabel(scroll, text="No questions added yet.", font=("Inter", 14), text_color="#9CA3AF").pack(pady=50)

    def add_round(self):
        self.round_count += 1
        new_timer = self.global_timer_ent.get() or "30"
        self.quiz_data["rounds"].append({"name": f"Round {self.round_count}", "timer": new_timer, "questions": []})
        self.round_label.configure(text=str(self.round_count))
        self.refresh_rounds_list()

    def remove_round(self):
        if self.round_count > 1:
            self.round_count -= 1
            self.quiz_data["rounds"].pop()
            self.round_label.configure(text=str(self.round_count))
            self.refresh_rounds_list()

    def refresh_rounds_list(self):
        for widget in self.rounds_scroll.winfo_children():
            widget.destroy()
            
        for i, rd in enumerate(self.quiz_data["rounds"]):
            card = ctk.CTkFrame(self.rounds_scroll, fg_color="white", corner_radius=12, border_width=1, border_color="#E5E7EB")
            card.pack(fill="x", pady=5, padx=5)
            
            # Index Icon
            ctk.CTkLabel(card, text=str(i+1), fg_color="#6366F1", text_color="white", corner_radius=8, width=30, height=30, font=("Inter", 12, "bold")).pack(side="left", padx=15, pady=15)
            
            # Editable Name (auto-save on focus out)
            name_en = ctk.CTkEntry(card, width=200, height=35, border_width=0, fg_color="#F9FAFB")
            name_en.insert(0, rd["name"])
            name_en.pack(side="left", padx=10)
            name_en.bind("<FocusOut>", lambda e, idx=i, entry=name_en: self.update_round_name(idx, entry.get()))
            
            # Action Buttons
            ctk.CTkButton(card, text="✍️ Manual", width=100, fg_color="#F3F4F6", text_color="black", 
                          command=lambda idx=i: self.manual_entry_ui(idx)).pack(side="right", padx=10)
            ctk.CTkButton(card, text="📄 Upload", width=80, fg_color="#EEF2FF", text_color="#4F46E5",
                          command=lambda idx=i: self.upload_action(idx)).pack(side="right", padx=5)
            
            # Question Count Badge
            ctk.CTkLabel(card, text=f"{len(rd['questions'])} Qs", text_color="#10B981", font=("Inter", 12, "bold")).pack(side="right", padx=20)

    def update_round_name(self, idx, new_name):
        if new_name.strip():
            self.quiz_data["rounds"][idx]["name"] = new_name.strip()

    # --- STEP 3: MANUAL ENTRY with per-question timer ---
    def manual_entry_ui(self, round_idx):
        self.clear_screen()
        round_data = self.quiz_data["rounds"][round_idx]
        
        # Header with back to rounds manager
        self.create_header(f"Adding to: {round_data['name']}", "Add MCQs manually", True, self.show_rounds_manager)
        
        input_card = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=20)
        input_card.pack(fill="both", expand=True, padx=10)
        
        # Question Text
        self.q_text = ctk.CTkTextbox(input_card, height=120, border_width=1, border_color="#F3F4F6", font=("Inter", 14))
        self.q_text.pack(fill="x", padx=20, pady=15)
        # Placeholder handle karne ke liye (Optional improvement)
        self.q_text.insert("0.0", "Question text...")

        # Options Grid
        opt_f = ctk.CTkFrame(input_card, fg_color="transparent")
        opt_f.pack(fill="x", padx=20)
        opt_f.grid_columnconfigure((0,1), weight=1)
        
        self.opt_a = ctk.CTkEntry(opt_f, placeholder_text="A", height=35); self.opt_a.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        self.opt_b = ctk.CTkEntry(opt_f, placeholder_text="B", height=35); self.opt_b.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.opt_c = ctk.CTkEntry(opt_f, placeholder_text="C", height=35); self.opt_c.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        self.opt_d = ctk.CTkEntry(opt_f, placeholder_text="D", height=35); self.opt_d.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Correct Answer Selection
        ctk.CTkLabel(input_card, text="Select Correct Option", font=("Inter", 12, "bold")).pack(pady=(10, 0))
        self.correct_var = ctk.StringVar(value="A")
        ctk.CTkSegmentedButton(input_card, values=["A", "B", "C", "D"], variable=self.correct_var).pack(pady=10)

        # Timer Row
        timer_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        timer_frame.pack(pady=10)
        ctk.CTkLabel(timer_frame, text="Timer (seconds):", font=("Inter", 12)).pack(side="left", padx=10)
        self.q_timer = ctk.CTkEntry(timer_frame, width=80, justify="center")
        self.q_timer.insert(0, round_data["timer"])
        self.q_timer.pack(side="left")

        # --- Workable Buttons Section ---
        
        # Row 1: Previous and Save
        btn_row = ctk.CTkFrame(input_card, fg_color="transparent")
        btn_row.pack(pady=(20, 10))

        # Previous Button: Round setup screen par wapis le jayega
        ctk.CTkButton(btn_row, text="← Previous", width=120, height=40, fg_color="#6B7280", 
                      command=self.show_rounds_manager).pack(side="left", padx=10)

        # Save Button: Current question save karke screen reset karega
        ctk.CTkButton(btn_row, text="Save & Add Another", width=180, height=40, fg_color="#6366F1", 
                      command=lambda: self.save_q(round_idx)).pack(side="left", padx=10)

        # Row 2: Final Finish Button
        # Ye button workable hai, poori quiz preview screen par le jayega
        ctk.CTkButton(input_card, text="Finish & Review All Rounds ✨", width=320, height=45, 
                      fg_color="#10B981", font=("Inter", 14, "bold"),
                      command=self.show_final_preview).pack(pady=(10, 20))
                      
    def save_q(self, idx):
        # Validation
        q_text = self.q_text.get("0.0", "end").strip()
        opt_a = self.opt_a.get().strip()
        opt_b = self.opt_b.get().strip()
        opt_c = self.opt_c.get().strip()
        opt_d = self.opt_d.get().strip()
        timer_val = self.q_timer.get().strip()

        if not q_text or not opt_a or not opt_b or not opt_c or not opt_d:
            messagebox.showerror("Missing fields", "Please fill in the question and all options.")
            return
        if not timer_val.isdigit() or int(timer_val) <= 0:
            messagebox.showerror("Invalid timer", "Timer must be a positive number.")
            return

        q_data = {
            "question": q_text,
            "options": [opt_a, opt_b, opt_c, opt_d],
            "correct": self.correct_var.get(),
            "timer": timer_val
        }
        self.quiz_data["rounds"][idx]["questions"].append(q_data)
        messagebox.showinfo("Saved", "Question Added!")
        self.manual_entry_ui(idx)

    # --- NEW: UPLOAD ACTION (supports .pdf, .doc, .docx, images) ---
    def upload_action(self, round_idx):
        # Ask for file
        filetypes = [
            ("Supported files", "*.pdf *.doc *.docx *.png *.jpg *.jpeg"),
            ("PDF files", "*.pdf"),
            ("Word documents", "*.doc *.docx"),
            ("Images", "*.png *.jpg *.jpeg")
        ]
        filename = filedialog.askopenfilename(title="Select a file to import questions", filetypes=filetypes)
        if not filename:
            return

        ext = os.path.splitext(filename)[1].lower()
        text = ""

        # Extract text based on file type
        try:
            if ext == ".pdf":
                if not PDF_SUPPORT:
                    messagebox.showerror("Missing library", "Please install PyPDF2: pip install PyPDF2")
                    return
                with open(filename, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    for page in reader.pages:
                        text += page.extract_text() + "\n"

            elif ext in [".doc", ".docx"]:
                if not DOCX_SUPPORT:
                    messagebox.showerror("Missing library", "Please install python-docx: pip install python-docx")
                    return
                doc = Document(filename)
                for para in doc.paragraphs:
                    text += para.text + "\n"

            elif ext in [".png", ".jpg", ".jpeg"]:
                if not OCR_SUPPORT:
                    messagebox.showerror("Missing libraries", "Please install pillow and pytesseract, and ensure Tesseract is installed.")
                    return
                img = Image.open(filename)
                text = pytesseract.image_to_string(img)

            else:
                messagebox.showerror("Unsupported", "File type not supported.")
                return

        except Exception as e:
            messagebox.showerror("Error reading file", str(e))
            return

        if not text.strip():
            messagebox.showwarning("Empty", "No text could be extracted from the file.")
            return

        # Parse the extracted text into questions
        questions = self.parse_questions_from_text(text)
        if not questions:
            messagebox.showinfo("No questions", "No questions could be parsed. You may need to add them manually.")
            return

        # Add all parsed questions to the round
        round_data = self.quiz_data["rounds"][round_idx]
        for q in questions:
            # Ensure each question has a timer (use round's default if missing)
            if "timer" not in q:
                q["timer"] = round_data["timer"]
            round_data["questions"].append(q)

        messagebox.showinfo("Success", f"Added {len(questions)} questions from file.")
        self.refresh_rounds_list()  # Update question count badge

    def parse_questions_from_text(self, text):
        """
        Very basic parser: splits text by blank lines, then tries to interpret each block as a question.
        Expected format (example):
            Question 1 text?
            A) Option A
            B) Option B
            C) Option C
            D) Option D
        Or numbered: 1. Question ... then options.
        Returns list of question dicts.
        """
        lines = text.splitlines()
        questions = []
        current_q = {}
        buffer = []

        for line in lines:
            line = line.strip()
            if not line:
                if buffer:
                    # End of a block – try to parse
                    q = self._parse_block(buffer)
                    if q:
                        questions.append(q)
                    buffer = []
                continue
            buffer.append(line)

        # Last block
        if buffer:
            q = self._parse_block(buffer)
            if q:
                questions.append(q)

        return questions

    def _parse_block(self, lines):
        """Convert a list of lines (a block) into a question dict or None."""
        if len(lines) < 2:
            return None

        # Assume first line is the question
        question_text = lines[0].strip()
        # Remove common numbering like "1." or "Q1."
        import re
        question_text = re.sub(r'^\s*\d+\.\s*', '', question_text)
        question_text = re.sub(r'^\s*Q\d*\.?\s*', '', question_text, flags=re.I)

        # Remaining lines are options – try to extract A, B, C, D
        options = []
        for line in lines[1:]:
            # Remove option letters like "A)", "B.", etc.
            opt = re.sub(r'^\s*[A-D][\)\.]\s*', '', line.strip())
            if opt:
                options.append(opt)
            if len(options) >= 4:
                break

        # If we have at least 2 options, pad with empty strings
        while len(options) < 4:
            options.append("")

        # Crude guess for correct answer: look for markers like "*", "correct", or assume first
        correct = "A"  # default
        for i, opt in enumerate(lines[1:4]):  # check first few option lines
            if '*' in opt or 'correct' in opt.lower():
                correct = chr(ord('A') + i)
                break

        return {
            "question": question_text,
            "options": options[:4],
            "correct": correct,
            "timer": None  # will be filled later
        }

    # --- STEP 4: FINAL PREVIEW with confirmation ---
    def show_final_preview(self):
        self.clear_screen()
        self.create_header("Final Quiz Preview", "Check everything before saving to DB", True, self.show_rounds_manager)
        
        # Category card
        cat_card = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=15, border_width=1, border_color="#E5E7EB")
        cat_card.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(cat_card, text=f"📌 Category: {self.quiz_data['category']}", font=("Inter", 16, "bold"), text_color="#1F2937").pack(pady=15)

        scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", height=300)
        scroll.pack(fill="both", expand=True, padx=10)

        for rd in self.quiz_data["rounds"]:
            ctk.CTkLabel(scroll, text=f"📍 {rd['name']}  (Default timer: {rd['timer']}s)", font=("Inter", 18, "bold"), text_color="#6366F1").pack(anchor="w", pady=(15,5))
            for q in rd["questions"]:
                f = ctk.CTkFrame(scroll, fg_color="white", corner_radius=10, border_width=1, border_color="#E5E7EB")
                f.pack(fill="x", pady=2, padx=10)
                ctk.CTkLabel(f, text=f"Q: {q['question'][:60]}...", font=("Inter", 12)).pack(side="left", padx=15, pady=10)
                ctk.CTkLabel(f, text=f"Timer: {q['timer']}s", text_color="gray").pack(side="right", padx=15)

        # Confirm & Upload button with validation
        ctk.CTkButton(self.main_container, text="Confirm & Upload Quiz 🚀", fg_color="#10B981", height=50, 
                      command=self.confirm_and_push).pack(fill="x", pady=20)

    def confirm_and_push(self):
        # Check if any round has zero questions
        empty_rounds = [rd['name'] for rd in self.quiz_data["rounds"] if len(rd['questions']) == 0]
        if empty_rounds:
            msg = "The following rounds have no questions:\n" + "\n".join(empty_rounds) + "\n\nContinue anyway?"
            if not messagebox.askyesno("Empty Rounds", msg):
                return
        # Final confirmation
        if messagebox.askyesno("Confirm Upload", "Ready to push this quiz to the database?"):
            self.push_to_db()

    def push_to_db(self):
        # Database logic here
        messagebox.showinfo("Success", "Quiz is now LIVE!")
        self.show_step_1()