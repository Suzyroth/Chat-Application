 # database.py
import sqlite3
import hashlib
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER,
                receiver_id INTEGER,
                message_text TEXT,
                message_file BLOB,
                file_name TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users (id),
                FOREIGN KEY (receiver_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def register_user(self, username, password):
        """Register new user with hashed password"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                         (username, password_hash))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def authenticate_user(self, username, password):
        """Authenticate user"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=? AND password_hash=?", 
                      (username, password_hash))
        user_id = cursor.fetchone()
        conn.close()
        return user_id[0] if user_id else None
    
    def get_user_by_id(self, user_id):
        """Get user info by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM users WHERE id=?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def save_message(self, sender_id, receiver_id, message_text=None, file_data=None, file_name=None):
        """Save message to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO messages (sender_id, receiver_id, message_text, message_file, file_name)
            VALUES (?, ?, ?, ?, ?)
        ''', (sender_id, receiver_id, message_text, file_data, file_name))
        conn.commit()
        conn.close()
    
    def get_message_history(self, user_id1, user_id2, limit=50):
        """Get message history between two users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT sender_id, receiver_id, message_text, message_file, file_name, timestamp
            FROM messages 
            WHERE (sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?)
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id1, user_id2, user_id2, user_id1, limit))
        messages = cursor.fetchall()
        conn.close()
        return messages[::-1]  # Reverse to chronological order
