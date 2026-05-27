import json
import os
import hashlib

USERS_FILE = "users.json"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

def register_user(name, email, password):
    users = load_users()
    if email in users:
        return False, "Email already registered!"
    users[email] = {
        "name": name,
        "password": hash_password(password)
    }
    save_users(users)
    return True, "Success"

def login_user(email, password):
    users = load_users()
    if email not in users:
        return False, None, "Email not found!"
    if users[email]["password"] != hash_password(password):
        return False, None, "Wrong password!"
    return True, users[email]["name"], "Success"