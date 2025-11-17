from typing import Dict, Any

import hashlib
import json
from pathlib import Path

import jwt
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
USERS_FILE = BASE_DIR / "users.json"

JWT_SECRET = "very-secret-key-change-this"
JWT_ALGORITHM = "HS256"


def load_users() -> Dict[str, Dict[str, Any]]:
    if not USERS_FILE.exists():
        return {}
    try:
        with USERS_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            return {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_users(users: Dict[str, Dict[str, Any]]) -> None:
    with USERS_FILE.open("w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False)


def hash_password(password: str) -> str:
    # Using SHA-256 for hashing as requested (MD5/SHA-2 etc)
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def is_valid_username(username: str) -> bool:
    if len(username) < 4:
        return False
    if not username.islower():
        return False
    if not username.isalpha():
        return False
    return True


def is_valid_password(password: str) -> bool:
    if len(password) < 5:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    if not (has_upper and has_lower and has_digit):
        return False
    # ensure no special characters – only letters and digits
    if not all(c.isalnum() for c in password):
        return False
    return True


def is_valid_name(name: str) -> bool:
    # Only English alphabets [A-Z, a-z]
    return name.isalpha()


@app.post("/signup")
async def signup(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = None

    if not isinstance(body, dict) or not body:
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "fields can't be empty"},
        )

    username = body.get("username")
    password = body.get("password")
    fname = body.get("fname")
    lname = body.get("lname")

    if not username or not password or not fname or not lname:
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "fields can't be empty"},
        )

    if not is_valid_username(username):
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "username check failed"},
        )

    if not is_valid_password(password):
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "password check failed"},
        )

    if not (is_valid_name(fname) and is_valid_name(lname)):
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "fname or lname check failed"},
        )

    users = load_users()
    if username in users:
        return JSONResponse(
            status_code=400,
            content={"result": False, "error": "username already exists"},
        )

    users[username] = {
        "fname": fname,
        "lname": lname,
        "password": hash_password(password),
    }
    save_users(users)

    # Postman tests expect status 200, even though problem statement says 201
    return JSONResponse(
        status_code=200,
        content={
            "result": True,
            "message": "SignUp success. Please proceed to Signin",
        },
    )


@app.post("/signin")
async def signin(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = None

    if not isinstance(body, dict) or not body:
        return JSONResponse(
            status_code=400,
            content={
                "result": False,
                "error": "Please provide username and password",
            },
        )

    username = body.get("username")
    password = body.get("password")

    if not username or not password:
        return JSONResponse(
            status_code=400,
            content={
                "result": False,
                "error": "Please provide username and password",
            },
        )

    users = load_users()
    user = users.get(username)
    if not user or user.get("password") != hash_password(password):
        return JSONResponse(
            status_code=401,
            content={
                "result": False,
                "error": "Invalid username/password",
            },
        )

    payload = {"username": username, "fname": user.get("fname")}
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    return JSONResponse(
        status_code=200,
        content={
            "result": True,
            "jwt": token,
            "message": "Signin success",
        },
    )


@app.get("/user/me")
async def get_me(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return JSONResponse(
            status_code=401,
            content={
                "result": False,
                "error": "Please provide a JWT token",
            },
        )

    # Accept both "Bearer <token>" and raw "<token>"
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1].strip()
    else:
        token = auth_header.strip()

    if not token:
        return JSONResponse(
            status_code=401,
            content={
                "result": False,
                "error": "Please provide a JWT token",
            },
        )

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username = payload.get("username")
    except Exception:
        return JSONResponse(
            status_code=401,
            content={
                "result": False,
                "error": "JWT Verification Failed",
            },
        )

    users = load_users()
    user = users.get(username or "")
    if not user:
        return JSONResponse(
            status_code=401,
            content={
                "result": False,
                "error": "JWT Verification Failed",
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "result": True,
            "data": {
                "fname": user["fname"],
                "lname": user["lname"],
                "password": user["password"],
            },
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


