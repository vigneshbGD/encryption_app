# Advanced Encryption/Decryption Web Application

## Overview

The Advanced Encryption/Decryption Web Application is a modern security tool written in Python and Flask, providing both **text** and **file encryption** features, covering popular classic ciphers and strong AES-based encryption. It supports password-based protection, multiple file formats, and a sleek, tabbed web interface.

---

## Features

- **Text Encryption/Decryption**
  - Caesar, Vigenère, Custom XOR ciphers
- **File Encryption/Decryption**
  - AES-256-standard (via `cryptography.Fernet`)
  - Optional: Custom XOR, Caesar, Vigenère (demo/educational)
- **Custom Encrypted Extension**
  - All encrypted files exported as `.enc`
- **Password-based Security**
  - No storage of keys or files server-side after operation
- **Modern UI**
  - Responsive, tabbed interface with live feedback

---

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd encryption_app
   ```

2. **(Optional) Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install requirements**
   ```bash
   pip install -r requirements.txt
   ```

   **requirements.txt**
   ```
   Flask==2.3.3
   cryptography==41.0.3
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   - Visit [http://localhost:5000](http://localhost:5000)

---

## Project Structure

```
encryption_app/
│
├── app.py                 # Flask web backend
├── uploads/              # Temp storage for original files (auto-deleted)
├── encrypted/            # Storage for encrypted/decrypted file outputs
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/style.css     # Styles for the interface
│   └── js/script.js      # Browser-side code
├── ciphers/
│   └── cipher_methods.py # All encryption/decryption logic
└── requirements.txt      # Python dependencies
```

---

## Usage Guide

### Text Encryption

1. **Select _Text Encryption_ tab.**
2. Choose a cipher (Caesar, Vigenère, Custom).
3. Enter the message and the appropriate key/password.
4. Click **Encrypt** (🔒) or **Decrypt** (🔓).
5. Copy, use, or share your secure message.

### File Encryption

1. **Select _File Encryption_ tab.**
2. Choose Encrypt or Decrypt.
3. **For Encryption:**
   - Upload a file (PDF, TXT, DOCX, JPG, PNG, etc.).
   - Enter a **strong password** and select Preferred Algorithm (`Advanced` = AES-256 recommended).
   - Click **Encrypt File** (downloads a `.enc` file).
4. **For Decryption:**
   - Upload the `.enc` file.
   - Enter the password and specify the original file extension.
   - Click **Decrypt File** (output will be original format with `_decrypted` suffix).

---

## API Reference

### `POST /encrypt` and `POST /decrypt`

- Accepts: `JSON`:
  - `text`: (string) Input text.
  - `cipher_type`: ('caesar' | 'vigenere' | 'custom')
  - `key`: key or password
- Returns: 
  ```json
  { "result": "..." } 
  ```
  or 
  ```json
  { "error": "..." }
  ```

### `POST /upload-encrypt`

- Accepts: Multipart-Form
  - `file`: file to encrypt
  - `key`: password
  - `cipher_type`: ('advanced' | 'custom' | 'caesar' | 'vigenere')
- Returns:
  ```json
  { "success": true, "encrypted_filename": "..." }
  ```

### `POST /upload-decrypt`

- Accepts: Multipart-Form
  - `file`: `.enc` file
  - `key`: password
  - `cipher_type`: ('advanced' | 'custom' | 'caesar' | 'vigenere')
  - `original_extension`: e.g., `.pdf`, `.txt`, etc.
- Returns:
  ```json
  { "success": true, "decrypted_filename": "..." }
  ```

### `GET /download/<filename>`

- Direct download endpoint for encrypted/decrypted files.

---

## Security Features

- **Text encryption is demo/educational:** use strong algorithms for real security (AES for files/default)
- **Passwords are not stored**
- **Files are deleted from server after operation**
- **AES encryption uses PBKDF2 w/ SHA-256 for key derivation**
- Max file size: 16MB (can be adjusted)

> ⚠️ Note: Caesar/Vigenère ciphers are not suitable for secure use; they are provided for learning.

---

## Troubleshooting

- **Key does not work for decrypting files?** Ensure:
  1. Same password used for encryption and decryption.
  2. Correct algorithm and correct original file extension.
- **File size exceeded?** Default max is 16MB; adjust `MAX_CONTENT_LENGTH` in `app.py` if required.
- **App does not start?** Check Python >= 3.8 and dependencies.

---

## Contributing

1. Fork this repository.
2. Create a new branch.
3. Add your feature or bugfix.
4. Submit a Pull Request.

---

## License

This project is for educational purposes. Do **NOT** use weak ciphers for actual sensitive information.

---

_Made with ❤️ using Flask, cryptography, HTML5, and pure CSS/JS._