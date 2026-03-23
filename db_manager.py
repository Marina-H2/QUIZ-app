import sqlite3

class DatabaseManager:
    def __init__(self, db_name="database/quiz_data.db"):
        self.db_name = db_name
        self.create_tables()

    def get_connection(self):
        """Creates and returns a connection to the database."""
        return sqlite3.connect(self.db_name)
    
    def create_new_quiz(self, title, category):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO quizzes (title, category) VALUES (?, ?)", (title, category))
        quiz_id = cursor.lastrowid # Yeh naye banne wale quiz ki ID return karega
        conn.commit()
        conn.close()
        return quiz_id

    def add_question(self, quiz_id, q, a, b, c, d, correct):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO questions (quiz_id, question_text, opt_a, opt_b, opt_c, opt_d, correct_ans) 
                          VALUES (?, ?, ?, ?, ?, ?, ?)''', (quiz_id, q, a, b, c, d, correct))
        conn.commit()
        conn.close()    

    def is_first_run(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        # Hum check kar rahe hain ke kya sirf 1 admin hai aur uska password default '1234' hai?
        cursor.execute("SELECT * FROM admins WHERE username='admin' AND password='1234'")
        result = cursor.fetchone()
        conn.close()
        return result is not None  # Agar mil gaya, matlab abhi tak change nahi hua

    def create_tables(self):
        """Initializes the database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 1. Admin Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')

        # 2. Quiz Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                time_limit_mins INTEGER DEFAULT 10
            )
        ''')

        # 3. Questions Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER,
                question_text TEXT NOT NULL,
                opt_a TEXT, opt_b TEXT, opt_c TEXT, opt_d TEXT,
                correct_ans TEXT,
                FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
            )
        ''')

        # 4. Results Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_name TEXT,
                score INTEGER,
                quiz_id INTEGER,
                FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
            )
        ''')

        # Default Admin check
        cursor.execute("SELECT * FROM admins")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ("admin", "1234"))

        conn.commit()
        conn.close()
        print("✅ Database & Tables initialized successfully.")

if __name__ == "__main__":
    import os
    if not os.path.exists('database'):
        os.makedirs('database')
    db = DatabaseManager()