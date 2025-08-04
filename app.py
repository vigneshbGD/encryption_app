import os
import base64
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from ciphers.cipher_methods import CipherMethods

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ENCRYPTED_FOLDER'] = 'encrypted'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['ENCRYPTED_FOLDER'], exist_ok=True)

cipher = CipherMethods()

ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'jpg', 'jpeg', 'png', 'zip', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt():
    try:
        data = request.get_json()
        text = data.get('text', '')
        cipher_type = data.get('cipher_type', 'caesar')
        key = data.get('key', '')
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        if cipher_type == 'caesar':
            if not key.isdigit():
                return jsonify({'error': 'Caesar cipher requires numeric key'}), 400
            result = cipher.caesar_encrypt(text, int(key))
        elif cipher_type == 'vigenere':
            if not key.isalpha():
                return jsonify({'error': 'Vigenère cipher requires alphabetic key'}), 400
            result = cipher.vigenere_encrypt(text, key)
        elif cipher_type == 'custom':
            if not key:
                return jsonify({'error': 'Custom cipher requires a key'}), 400
            result = cipher.custom_encrypt(text, key)
        else:
            return jsonify({'error': 'Invalid cipher type'}), 400
            
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/decrypt', methods=['POST'])
def decrypt():
    try:
        data = request.get_json()
        text = data.get('text', '')
        cipher_type = data.get('cipher_type', 'caesar')
        key = data.get('key', '')
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        if cipher_type == 'caesar':
            if not key.isdigit():
                return jsonify({'error': 'Caesar cipher requires numeric key'}), 400
            result = cipher.caesar_decrypt(text, int(key))
        elif cipher_type == 'vigenere':
            if not key.isalpha():
                return jsonify({'error': 'Vigenère cipher requires alphabetic key'}), 400
            result = cipher.vigenere_decrypt(text, key)
        elif cipher_type == 'custom':
            if not key:
                return jsonify({'error': 'Custom cipher requires a key'}), 400
            result = cipher.custom_decrypt(text, key)
        else:
            return jsonify({'error': 'Invalid cipher type'}), 400
            
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload-encrypt', methods=['POST'])
def upload_encrypt():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        cipher_type = request.form.get('cipher_type', 'custom')
        key = request.form.get('key', '')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        if not key:
            return jsonify({'error': 'Encryption key is required'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read file content as bytes
        with open(filepath, 'rb') as f:
            file_data = f.read()
        
        # Encrypt file data
        encrypted_data = cipher.encrypt_file_data(file_data, key, cipher_type)
        
        # Create encrypted filename with custom extension
        name, ext = os.path.splitext(filename)
        encrypted_filename = f"{name}.enc"
        encrypted_filepath = os.path.join(app.config['ENCRYPTED_FOLDER'], encrypted_filename)
        
        # Save encrypted file
        with open(encrypted_filepath, 'wb') as f:
            f.write(encrypted_data)
        
        # Clean up original file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'encrypted_filename': encrypted_filename,
            'original_extension': ext,
            'file_size': len(file_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload-decrypt', methods=['POST'])
def upload_decrypt():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No encrypted file uploaded'}), 400
        
        file = request.files['file']
        cipher_type = request.form.get('cipher_type', 'custom')
        key = request.form.get('key', '')
        original_extension = request.form.get('original_extension', '.txt')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not key:
            return jsonify({'error': 'Decryption key is required'}), 400
        
        # Save uploaded encrypted file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read encrypted file content
        with open(filepath, 'rb') as f:
            encrypted_data = f.read()
        
        # Decrypt file data
        decrypted_data = cipher.decrypt_file_data(encrypted_data, key, cipher_type)
        
        if decrypted_data is None:
            return jsonify({'error': 'Decryption failed. Invalid key or corrupted file.'}), 400
        
        # Create decrypted filename
        name = os.path.splitext(filename)[0]
        if name.endswith('_encrypted'):
            name = name[:-10]  # Remove '_encrypted' suffix
        decrypted_filename = f"{name}_decrypted{original_extension}"
        decrypted_filepath = os.path.join(app.config['ENCRYPTED_FOLDER'], decrypted_filename)
        
        # Save decrypted file
        with open(decrypted_filepath, 'wb') as f:
            f.write(decrypted_data)
        
        # Clean up uploaded encrypted file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'decrypted_filename': decrypted_filename,
            'file_size': len(decrypted_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    try:
        return send_file(
            os.path.join(app.config['ENCRYPTED_FOLDER'], filename),
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    app.run(debug=True)
