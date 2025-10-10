import os, hashlib, hmac, secrets
from dotenv import load_dotenv
from flask import session

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "please_change_me")

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 150_000)
    return f'{salt}${dk.hex()}'

def verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, stored = password_hash.split('$', 1)
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 150_000)
    return hmac.compare_digest(stored, dk.hex())

def login_user(user_id: int):
    session['user_id'] = user_id

def logout_user():
    session.pop('user_id', None)

def current_user_id():
    return session.get('user_id')
