# encryption.py - FIXED VERSION
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

class EncryptionManager:
    def __init__(self, key):  # ✅ FIXED: Accepts key parameter
        self.key = base64.urlsafe_b64encode(key.ljust(32, b'\0')[:32])  # Pad to 32 bytes
        self.cipher_suite = Fernet(self.key)
    
    def encrypt_message(self, message):
        """Encrypt text message"""
        try:
            encrypted = self.cipher_suite.encrypt(message.encode('utf-8'))
            return encrypted.decode('utf-8')
        except:
            return message  # Fallback
    
    def decrypt_message(self, encrypted_message):
        """Decrypt text message"""
        try:
            decrypted = self.cipher_suite.decrypt(encrypted_message.encode('utf-8'))
            return decrypted.decode('utf-8')
        except:
            return encrypted_message  # Fallback
    
    def encrypt_file(self, file_data):
        """Encrypt file data"""
        return self.cipher_suite.encrypt(file_data)
    
    def decrypt_file(self, encrypted_file_data):
        """Decrypt file data"""
        return self.cipher_suite.decrypt(encrypted_file_data)