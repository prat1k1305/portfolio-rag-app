import sqlite3
from datetime import datetime, timezone
from passlib.context import CryptContext
from pathlib import Path

# DB_PATH = "app/server/db/users.sqlite3"
DB_PATH = Path(__file__).parent / "users.sqlite3"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Ensure the users table exists
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    hashed_password TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT,
    disabled INTEGER DEFAULT 0,
    user_group TEXT NOT NULL DEFAULT 'user'
)''')
# Try to add user_group column if table already exists
try:
    c.execute("ALTER TABLE users ADD COLUMN user_group TEXT NOT NULL DEFAULT 'user'")
except sqlite3.OperationalError:
    pass  # Column already exists
conn.commit()
conn.close()

def create_user(username: str, email: str, password: str, user_group: str = 'user'):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    hashed_password = pwd_context.hash(password)
    now = datetime.now(timezone.utc).isoformat()
    try:
        c.execute("INSERT INTO users (username, email, hashed_password, created_at, user_group) VALUES (?, ?, ?, ?, ?)",
                  (username, email, hashed_password, now, user_group))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return None
    conn.close()
    return get_user_by_email(email)

def get_user_by_email(email: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, username, email, hashed_password, created_at, updated_at, disabled, user_group FROM users WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0],
            "username": row[1],
            "email": row[2],
            "hashed_password": row[3],
            "created_at": row[4],
            "updated_at": row[5],
            "disabled": bool(row[6]),
            "user_group": row[7]
        }
    return None

def update_user(email: str, username: str = None, password: str = None, user_group: str = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    user = get_user_by_email(email)
    if not user:
        conn.close()
        return None
    updates = []
    params = []
    if username:
        updates.append("username=?")
        params.append(username)
    if password:
        updates.append("hashed_password=?")
        params.append(pwd_context.hash(password))
    if user_group:
        updates.append("user_group=?")
        params.append(user_group)
    if not updates:
        conn.close()
        return user
    updates.append("updated_at=?")
    params.append(datetime.now(timezone.utc).isoformat())
    params.append(email)
    c.execute(f"UPDATE users SET {', '.join(updates)} WHERE email=?", params)
    conn.commit()
    conn.close()
    return get_user_by_email(email)

def delete_user(email: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE email=?", (email,))
    conn.commit()
    conn.close()
    return True

def verify_password(email: str, password: str):
    user = get_user_by_email(email)
    if not user:
        return False
    return pwd_context.verify(password, user["hashed_password"])

def list_all_users():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, username, email, hashed_password, created_at, updated_at, disabled, user_group FROM users")
    rows = c.fetchall()
    conn.close()
    users = []
    for row in rows:
        users.append({
            "id": row[0],
            "username": row[1],
            "email": row[2],
            "hashed_password": row[3],
            "created_at": row[4],
            "updated_at": row[5],
            "disabled": bool(row[6]),
            "user_group": row[7]
        })
    return users
