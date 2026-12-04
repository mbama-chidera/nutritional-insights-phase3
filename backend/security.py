"""Salted password hashes and opaque expiring session token helpers."""
import base64
import hashlib
import hmac
import secrets

ITERATIONS = 600_000


def hash_password(password):
    if not isinstance(password, str) or not 12 <= len(password) <= 128:
        raise ValueError('Use a password between 12 and 128 characters')
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, ITERATIONS)
    return '$'.join(['pbkdf2_sha256', str(ITERATIONS),
                     base64.b64encode(salt).decode(), base64.b64encode(digest).decode()])


def verify_password(password, encoded):
    try:
        algorithm, rounds, salt, expected = encoded.split('$')
        if algorithm != 'pbkdf2_sha256' or not 12 <= len(password) <= 128:
            return False
        actual = hashlib.pbkdf2_hmac('sha256', password.encode(), base64.b64decode(salt), int(rounds))
        return hmac.compare_digest(actual, base64.b64decode(expected))
    except (ValueError, TypeError):
        return False


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()
