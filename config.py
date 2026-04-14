# config.py
import os

# Server Configuration
HOST = '127.0.0.1'
PORT = 55555
BUFFER_SIZE = 4096

# Database Configuration
DB_PATH = 'chat_database.db'

# Encryption
ENCRYPTION_KEY = b'my-super-secret-key-1234567890123456'  # 32 bytes for AES-256

# UI Configuration
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
CHAT_ICON = 'assets/chat_icon.png'  # Add your icon here
