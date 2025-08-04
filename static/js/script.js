document.addEventListener('DOMContentLoaded', function() {
    // Text encryption elements
    const inputText = document.getElementById('inputText');
    const outputText = document.getElementById('outputText');
    const cipherType = document.getElementById('cipherType');
    const key = document.getElementById('key');
    const keyHelp = document.getElementById('keyHelp');
    const encryptBtn = document.getElementById('encryptBtn');
    const decryptBtn = document.getElementById('decryptBtn');
    const clearBtn = document.getElementById('clearBtn');
    const copyBtn = document.getElementById('copyBtn');
    
    // File encryption elements
    const fileInput = document.getElementById('fileInput');
    const fileName = document.getElementById('fileName');
    const encryptedFileInput = document.getElementById('encryptedFileInput');
    const encryptedFileName = document.getElementById('encryptedFileName');
    const fileCipherType = document.getElementById('fileCipherType');
    const fileKey = document.getElementById('fileKey');
    const decryptCipherType = document.getElementById('decryptCipherType');
    const decryptKey = document.getElementById('decryptKey');
    const originalExtension = document.getElementById('originalExtension');
    const encryptFileBtn = document.getElementById('encryptFileBtn');
    const decryptFileBtn = document.getElementById('decryptFileBtn');
    const fileResult = document.getElementById('fileResult');
    const downloadBtn = document.getElementById('downloadBtn');
    
    // Tab and error elements
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const fileTabBtns = document.querySelectorAll('.file-tab-btn');
    const fileOperations = document.querySelectorAll('.file-operation');
    const errorMessage = document.getElementById('errorMessage');
    
    let currentDownloadFile = '';

    // Tab switching
    tabBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabName = this.dataset.tab;
            
            // Update tab buttons
            tabBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Update tab content
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${tabName}-tab`) {
                    content.classList.add('active');
                }
            });
            
            hideError();
        });
    });

    // File operation tab switching
    fileTabBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const operation = this.dataset.operation;
            
            // Update tab buttons
            fileTabBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Update operation content
            fileOperations.forEach(op => {
                op.classList.remove('active');
                if (op.id === `${operation}-operation`) {
                    op.classList.add('active');
                }
            });
            
            hideError();
            hideFileResult();
        });
    });

    // File input handlers
    fileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            fileName.textContent = this.files[0].name;
            fileName.style.color = '#2c3e50';
        } else {
            fileName.textContent = 'No file selected';
            fileName.style.color = '#7f8c8d';
        }
    });

    encryptedFileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            encryptedFileName.textContent = this.files[0].name;
            encryptedFileName.style.color = '#2c3e50';
        } else {
            encryptedFileName.textContent = 'No file selected';
            encryptedFileName.style.color = '#7f8c8d';
        }
    });

    // Text encryption functionality (existing code)
    cipherType.addEventListener('change', updateKeyHelp);

    function updateKeyHelp() {
        const selected = cipherType.value;
        const helpTexts = {
            'caesar': 'Numeric key (e.g., 3, 7, 13)',
            'vigenere': 'Alphabetic key (e.g., SECRET, KEYWORD)',
            'custom': 'Any string key (e.g., mypassword123)'
        };
        keyHelp.textContent = helpTexts[selected];
    }

    encryptBtn.addEventListener('click', () => performTextOperation('encrypt'));
    decryptBtn.addEventListener('click', () => performTextOperation('decrypt'));

    clearBtn.addEventListener('click', function() {
        inputText.value = '';
        outputText.value = '';
        key.value = '';
        hideError();
    });

    copyBtn.addEventListener('click', function() {
        if (outputText.value) {
            outputText.select();
            document.execCommand('copy');
            
            const originalText = copyBtn.textContent;
            copyBtn.textContent = '✅ Copied!';
            copyBtn.style.background = 'linear-gradient(135deg, #27ae60, #2ecc71)';
            
            setTimeout(() => {
                copyBtn.textContent = originalText;
                copyBtn.style.background = 'linear-gradient(135deg, #9b59b6, #8e44ad)';
            }, 2000);
        }
    });

    // File encryption functionality
    encryptFileBtn.addEventListener('click', function() {
        const file = fileInput.files[0];
        const password = fileKey.value.trim();
        const cipher = fileCipherType.value;

        if (!file) {
            showError('Please select a file to encrypt');
            return;
        }

        if (!password) {
            showError('Please enter an encryption password');
            return;
        }

        uploadAndEncrypt(file, password, cipher);
    });

    decryptFileBtn.addEventListener('click', function() {
        const file = encryptedFileInput.files[0];
        const password = decryptKey.value.trim();
        const cipher = decryptCipherType.value;
        const extension = originalExtension.value;

        if (!file) {
            showError('Please select an encrypted file');
            return;
        }

        if (!password) {
            showError('Please enter the decryption password');
            return;
        }

        uploadAndDecrypt(file, password, cipher, extension);
    });

    downloadBtn.addEventListener('click', function() {
        if (currentDownloadFile) {
            window.location.href = `/download/${currentDownloadFile}`;
        }
    });

    function performTextOperation(operation) {
        const text = inputText.value.trim();
        const keyValue = key.value.trim();
        const cipher = cipherType.value;

        hideError();

        if (!text) {
            showError('Please enter some text to ' + operation);
            return;
        }

        if (!keyValue) {
            showError('Please enter a key');
            return;
        }

        const btn = operation === 'encrypt' ? encryptBtn : decryptBtn;
        btn.disabled = true;
        btn.classList.add('loading');

        const requestData = {
            text: text,
            cipher_type: cipher,
            key: keyValue
        };

        fetch('/' + operation, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                outputText.value = data.result;
            }
        })
        .catch(error => {
            showError('An error occurred: ' + error.message);
        })
        .finally(() => {
            btn.disabled = false;
            btn.classList.remove('loading');
        });
    }

    function uploadAndEncrypt(file, password, cipher) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('key', password);
        formData.append('cipher_type', cipher);

        encryptFileBtn.disabled = true;
        encryptFileBtn.classList.add('loading');
        hideError();
        hideFileResult();

        fetch('/upload-encrypt', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                showFileResult(
                    'File Encrypted Successfully! 🎉',
                    `Original: ${file.name} (${formatFileSize(data.file_size)})\nEncrypted: ${data.encrypted_filename}`,
                    data.encrypted_filename
                );
                // Clear form
                fileInput.value = '';
                fileName.textContent = 'No file selected';
                fileName.style.color = '#7f8c8d';
                fileKey.value = '';
            }
        })
        .catch(error => {
            showError('Upload failed: ' + error.message);
        })
        .finally(() => {
            encryptFileBtn.disabled = false;
            encryptFileBtn.classList.remove('loading');
        });
    }

    function uploadAndDecrypt(file, password, cipher, extension) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('key', password);
        formData.append('cipher_type', cipher);
        formData.append('original_extension', extension);

        decryptFileBtn.disabled = true;
        decryptFileBtn.classList.add('loading');
        hideError();
        hideFileResult();

        fetch('/upload-decrypt', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                showFileResult(
                    'File Decrypted Successfully! 🎉',
                    `Encrypted: ${file.name}\nDecrypted: ${data.decrypted_filename} (${formatFileSize(data.file_size)})`,
                    data.decrypted_filename
                );
                // Clear form
                encryptedFileInput.value = '';
                encryptedFileName.textContent = 'No file selected';
                encryptedFileName.style.color = '#7f8c8d';
                decryptKey.value = '';
            }
        })
        .catch(error => {
            showError('Decryption failed: ' + error.message);
        })
        .finally(() => {
            decryptFileBtn.disabled = false;
            decryptFileBtn.classList.remove('loading');
        });
    }

    function showFileResult(title, details, filename) {
        document.getElementById('operationStatus').textContent = title;
        document.getElementById('fileDetails').textContent = details;
        currentDownloadFile = filename;
        fileResult.style.display = 'block';
    }

    function hideFileResult() {
        fileResult.style.display = 'none';
        currentDownloadFile = '';
    }

    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
        setTimeout(hideError, 5000);
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }

    // Initialize
    updateKeyHelp();
});
