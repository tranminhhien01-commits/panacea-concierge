import sys
import os

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app", "backend")))

from security import scrub_pii, encrypt_data, decrypt_data

def test_scrub_pii():
    text = "Contact Jane Doe at jane.doe@example.com or call 555-123-4567. SSN is 123-45-6789."
    scrubbed = scrub_pii(text)
    assert "jane.doe@example.com" not in scrubbed
    assert "555-123-4567" not in scrubbed
    assert "123-45-6789" not in scrubbed
    assert "[EMAIL_REDACTED]" in scrubbed
    assert "[PHONE_REDACTED]" in scrubbed
    assert "[SSN_REDACTED]" in scrubbed

def test_encryption_decryption():
    plain = "Sensitive patient diagnostics info."
    passphrase = "SuperSecretPassword123!"
    
    encrypted = encrypt_data(plain, passphrase)
    assert encrypted != plain
    
    decrypted = decrypt_data(encrypted, passphrase)
    assert decrypted == plain
