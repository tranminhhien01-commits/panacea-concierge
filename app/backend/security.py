import os
import base64
import re
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

# PII regex patterns
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
PHONE_REGEX = re.compile(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b')
SSN_REGEX = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')

def scrub_pii(text: str) -> str:
    """Scrubs common PII from the text before sending queries outside the agent boundaries."""
    if not text:
        return text
    # Replace email
    text = EMAIL_REGEX.sub("[EMAIL_REDACTED]", text)
    # Replace phone
    text = PHONE_REGEX.sub("[PHONE_REDACTED]", text)
    # Replace SSN
    text = SSN_REGEX.sub("[SSN_REDACTED]", text)
    return text

def derive_key(passphrase: str, salt: bytes) -> bytes:
    """Derives a 256-bit key from a passphrase and salt using PBKDF2."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return kdf.derive(passphrase.encode('utf-8'))

def encrypt_data(data: str, passphrase: str) -> str:
    """Encrypts text data using AES-GCM 256-bit encryption with a derived key."""
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = derive_key(passphrase, salt)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, data.encode('utf-8'), None)
    # Pack salt + nonce + ciphertext into a single base64 string
    packed = salt + nonce + ciphertext
    return base64.b64encode(packed).decode('utf-8')

def decrypt_data(encrypted_str: str, passphrase: str) -> str:
    """Decrypts base64-encoded encrypted data with a passphrase."""
    packed = base64.b64decode(encrypted_str.encode('utf-8'))
    if len(packed) < 28: # 16 (salt) + 12 (nonce)
        raise ValueError("Invalid encrypted data length")
    salt = packed[:16]
    nonce = packed[16:28]
    ciphertext = packed[28:]
    key = derive_key(passphrase, salt)
    aesgcm = AESGCM(key)
    decrypted = aesgcm.decrypt(nonce, ciphertext, None)
    return decrypted.decode('utf-8')
