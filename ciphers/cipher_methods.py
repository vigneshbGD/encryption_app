import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os

class CipherMethods:
    
    def caesar_encrypt(self, text, shift):
        """Caesar cipher encryption"""
        result = ""
        for char in text:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                result += chr((ord(char) - ascii_offset + shift) % 26 + ascii_offset)
            else:
                result += char
        return result
    
    def caesar_decrypt(self, text, shift):
        """Caesar cipher decryption"""
        return self.caesar_encrypt(text, -shift)
    
    def vigenere_encrypt(self, text, key):
        """Vigenère cipher encryption"""
        key = key.upper()
        result = ""
        key_index = 0
        
        for char in text:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                key_char = key[key_index % len(key)]
                shift = ord(key_char) - ord('A')
                result += chr((ord(char) - ascii_offset + shift) % 26 + ascii_offset)
                key_index += 1
            else:
                result += char
        return result
    
    def vigenere_decrypt(self, text, key):
        """Vigenère cipher decryption"""
        key = key.upper()
        result = ""
        key_index = 0
        
        for char in text:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                key_char = key[key_index % len(key)]
                shift = ord(key_char) - ord('A')
                result += chr((ord(char) - ascii_offset - shift) % 26 + ascii_offset)
                key_index += 1
            else:
                result += char
        return result
    
    def custom_encrypt(self, text, key):
        """Custom XOR-based cipher encryption"""
        result = ""
        for i, char in enumerate(text):
            key_char = key[i % len(key)]
            encrypted_char = chr(ord(char) ^ ord(key_char))
            result += encrypted_char
        return result.encode('unicode_escape').decode('ascii')
    
    def custom_decrypt(self, text, key):
        """Custom XOR-based cipher decryption"""
        try:
            decoded_text = text.encode('ascii').decode('unicode_escape')
            result = ""
            for i, char in enumerate(decoded_text):
                key_char = key[i % len(key)]
                decrypted_char = chr(ord(char) ^ ord(key_char))
                result += decrypted_char
            return result
        except:
            return "Invalid encrypted text format"
    
    def _generate_key_from_password(self, password: str, salt: bytes = None) -> bytes:
        """Generate encryption key from password using PBKDF2"""
        if salt is None:
            salt = b'stable_salt_for_demo'  # In production, use random salt
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def encrypt_file_data(self, file_data: bytes, password: str, cipher_type: str = 'custom') -> bytes:
        """Encrypt file data using various methods"""
        try:
            if cipher_type == 'custom' or cipher_type == 'advanced':
                # Use Fernet (AES 128) for file encryption - most secure
                key = self._generate_key_from_password(password)
                fernet = Fernet(key)
                encrypted_data = fernet.encrypt(file_data)
                return encrypted_data
            
            elif cipher_type == 'caesar':
                # For demonstration - not recommended for files
                # Convert bytes to base64, then apply caesar cipher
                b64_data = base64.b64encode(file_data).decode('ascii')
                shift = int(password) if password.isdigit() else 3
                encrypted_text = self.caesar_encrypt(b64_data, shift)
                return encrypted_text.encode('utf-8')
            
            elif cipher_type == 'vigenere':
                # For demonstration - not recommended for files
                b64_data = base64.b64encode(file_data).decode('ascii')
                encrypted_text = self.vigenere_encrypt(b64_data, password)
                return encrypted_text.encode('utf-8')
            
            else:
                # Default to XOR encryption
                result = bytearray()
                key_bytes = password.encode('utf-8')
                for i, byte in enumerate(file_data):
                    result.append(byte ^ key_bytes[i % len(key_bytes)])
                return bytes(result)
                
        except Exception as e:
            raise Exception(f"Encryption failed: {str(e)}")
    
    def decrypt_file_data(self, encrypted_data: bytes, password: str, cipher_type: str = 'custom') -> bytes:
        """Decrypt file data using various methods"""
        try:
            if cipher_type == 'custom' or cipher_type == 'advanced':
                # Use Fernet decryption
                key = self._generate_key_from_password(password)
                fernet = Fernet(key)
                decrypted_data = fernet.decrypt(encrypted_data)
                return decrypted_data
            
            elif cipher_type == 'caesar':
                # Reverse caesar cipher process
                encrypted_text = encrypted_data.decode('utf-8')
                shift = int(password) if password.isdigit() else 3
                decrypted_text = self.caesar_decrypt(encrypted_text, shift)
                return base64.b64decode(decrypted_text)
            
            elif cipher_type == 'vigenere':
                # Reverse vigenere cipher process
                encrypted_text = encrypted_data.decode('utf-8')
                decrypted_text = self.vigenere_decrypt(encrypted_text, password)
                return base64.b64decode(decrypted_text)
            
            else:
                # XOR decryption (same as encryption)
                result = bytearray()
                key_bytes = password.encode('utf-8')
                for i, byte in enumerate(encrypted_data):
                    result.append(byte ^ key_bytes[i % len(key_bytes)])
                return bytes(result)
                
        except Exception as e:
            return None  # Decryption failed
