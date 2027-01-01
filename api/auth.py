import os
import sqlite3

from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from dotenv import load_dotenv


# LOAD ENVIRONMENT VARIABLES

load_dotenv()

SECRET_KEY = os.getenv("ORBITAL_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "ORBITAL_SECRET_KEY is missing. Add it to your .env file."
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# DATABASE

DB_PATH = Path(__file__).resolve().parent.parent / "orbital_users.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_auth_db():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# PASSWORD HASHING

password_hash = PasswordHash.recommended()


def hash_password(password):

    return password_hash.hash(password)


def verify_password(plain_password, hashed_password):

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# USER MANAGEMENT

def create_user(username, password):

    hashed_password = hash_password(password)

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (username, hashed_password)
            VALUES (?, ?)
            """,
            (username, hashed_password)
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            "username": username
        }

    except sqlite3.IntegrityError:
        raise ValueError("Username already exists")

    finally:
        connection.close()


def get_user_by_username(username):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, username, hashed_password
            FROM users
            WHERE username = ?
            """,
            (username,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return {
            "id": row[0],
            "username": row[1],
            "hashed_password": row[2]
        }

    finally:
        connection.close()


def authenticate_user(username, password):

    user = get_user_by_username(username)

    if user is None:
        return None

    if not verify_password(
        password,
        user["hashed_password"]
    ):
        return None

    return user


# JWT TOKEN CREATION

def create_access_token(username):

    expiration = (
        datetime.now(timezone.utc)
        + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": username,
        "exp": expiration
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


# TOKEN VERIFICATION

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token"
)


def get_current_user(token: str = Depends(oauth2_scheme)):

    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except jwt.InvalidTokenError:
        raise credentials_exception

    user = get_user_by_username(username)

    if user is None:
        raise credentials_exception

    return {
        "id": user["id"],
        "username": user["username"]
    }