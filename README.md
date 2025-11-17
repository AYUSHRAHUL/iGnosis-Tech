## Project Overview

This repository contains a solution to the iGnosis backend task: a small authentication server implemented in **Python** using **FastAPI**, with user data stored in a local **JSON file** (no databases).

### Tech Stack
- **Language**: Python 3
- **Framework**: `fastapi`
- **Server**: `uvicorn`
- **JWT**: `PyJWT`
- **Storage**: `users.json` (plain JSON file in the project root)

### Main Files
- `main.py`: FastAPI application, endpoints, validation, and JWT handling.
- `users.json`: JSON store for user records.
- `requirements.txt`: Python dependency list.
- `assets/postman/collection.json`: Official Postman collection with tests for the task.

---

## How to Run the Server Locally

### 1. Prerequisites
- Python 3.x installed on your machine.
- (Optional but recommended) `virtualenv` or built‑in `venv` module.

### 2. Clone / open the project
Ensure you are in the project root:

```bash
cd C:\Users\rahul\Desktop\Internship\backend-task
```

### 3. Create and activate a virtual environment (optional but recommended)

```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your shell prompt.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the FastAPI server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:

```text
http://localhost:8000
```

Keep this terminal window running while you test the API.

---

## API Design & Implementation Details

### Data Model

Users are stored in `users.json` as a JSON object keyed by `username`:

```json
{
  "username_here": {
    "fname": "FirstName",
    "lname": "LastName",
    "password": "<sha256_hashed_password>"
  }
}
```

#### Password Hashing
- Passwords are hashed using **SHA‑256** (`hashlib.sha256`) before being stored.

#### JWT
- Library: `PyJWT`
- Algorithm: `HS256`
- Payload includes:
  - `username`
  - `fname`

---

## Validation Rules

The following validation rules are enforced to match the task requirements and the provided Postman tests.

- **username**
  - Only lowercase English alphabets (`a`–`z`).
  - No numbers, no special characters, no uppercase letters.
  - Minimum length: **4**.
  - Invalid username on signup results in:
    - HTTP 400
    - Body: `{"result": false, "error": "username check failed"}`

- **password**
  - Must contain at least:
    - 1 uppercase letter
    - 1 lowercase letter
    - 1 digit
  - Only letters and digits allowed (no special characters).
  - Minimum length: **5**.
  - Invalid password on signup results in:
    - HTTP 400
    - Body: `{"result": false, "error": "password check failed"}`

- **fname / lname**
  - Only English alphabets (`A`–`Z`, `a`–`z`).
  - On invalid `fname` or `lname`:
    - HTTP 400
    - Body: `{"result": false, "error": "fname or lname check failed"}`

- **Empty / missing fields (signup)**
  - If the request body is missing, empty, or any of `username`, `password`, `fname`, `lname` is missing or empty:
    - HTTP 400
    - Body: `{"result": false, "error": "fields can't be empty"}`

- **Unique username**
  - If the username already exists in `users.json`:
    - HTTP 400
    - Body: `{"result": false, "error": "username already exists"}`

- **Empty / missing fields (signin)**
  - If body is missing/empty or `username`/`password` is missing/empty:
    - HTTP 400
    - Body: `{"result": false, "error": "Please provide username and password"}`

- **Invalid credentials (signin)**
  - If the username does not exist or the password hash does not match:
    - HTTP 401
    - Body: `{"result": false, "error": "Invalid username/password"}`

- **Missing / invalid JWT (user info)**
  - Missing `Authorization` header:
    - HTTP 401
    - Body: `{"result": false, "error": "Please provide a JWT token"}`
  - Invalid or unverifiable JWT, or user not found:
    - HTTP 401
    - Body: `{"result": false, "error": "JWT Verification Failed"}`

---

## Endpoints

### POST `/signup`

- **Description**: Registers a new user; validates input and ensures unique username. Stores user in `users.json` with hashed password.
- **Request Body (JSON)**:

```json
{
  "username": "<username>",
  "password": "<password>",
  "fname": "<first_name>",
  "lname": "<last_name>"
}
```

- **Success Response**:
  - Status: **200** (aligned with the provided Postman collection)

```json
{
  "result": true,
  "message": "SignUp success. Please proceed to Signin"
}
```

- **Error Responses**:
  - Empty/missing fields:
    - `{"result": false, "error": "fields can't be empty"}`
  - Invalid username:
    - `{"result": false, "error": "username check failed"}`
  - Invalid password:
    - `{"result": false, "error": "password check failed"}`
  - Invalid first/last name:
    - `{"result": false, "error": "fname or lname check failed"}`
  - Username already exists:
    - `{"result": false, "error": "username already exists"}`

---

### POST `/signin`

- **Description**: Authenticates a user and returns a signed JWT token.
- **Request Body (JSON)**:

```json
{
  "username": "<username>",
  "password": "<password>"
}
```

- **Success Response**:
  - Status: **200**

```json
{
  "result": true,
  "jwt": "<jwt_token>",
  "message": "Signin success"
}
```

- **Error Responses**:
  - Missing/empty username or password:

```json
{
  "result": false,
  "error": "Please provide username and password"
}
```

  - Invalid credentials:

```json
{
  "result": false,
  "error": "Invalid username/password"
}
```

---

### GET `/user/me`

- **Description**: Returns the authenticated user’s information based on a JWT token.
- **Authentication**:
  - Uses the `Authorization` header.
  - Accepted formats:
    - `Authorization: Bearer <jwt_token>`
    - `Authorization: <jwt_token>`

- **Success Response**:
  - Status: **200**

```json
{
  "result": true,
  "data": {
    "fname": "<first_name>",
    "lname": "<last_name>",
    "password": "<hashed_password>"
  }
}
```

- **Error Responses**:
  - Missing token:

```json
{
  "result": false,
  "error": "Please provide a JWT token"
}
```

  - Invalid JWT:

```json
{
  "result": false,
  "error": "JWT Verification Failed"
}
```

---

## Testing with Postman (Recommended)

### 1. Import the collection

1. Open Postman.
2. Click **Import**.
3. Select the file `assets/postman/collection.json` from this project.
4. Click **Import** to add the `Hiring-Task` collection.

### 2. Configure collection variables

1. Click the `Hiring-Task` collection in the left sidebar.
2. Open the **Variables** tab.
3. Set:
   - `baseUrl` → `http://localhost:8000`
   - `username`, `password`, `fname`, `lname` as you like (defaults already present).
4. Click **Save**.

### 3. Run the happy path requests

- **Sign Up**
  - Request: `SIgn Up`
  - Sends `POST {{baseUrl}}/signup` with valid JSON body.
  - Expect: 200 status and `"SignUp success. Please proceed to Signin"`.

- **Sign In**
  - Request: `Sign In`
  - Sends `POST {{baseUrl}}/signin` with username/password.
  - Expect: 200 status, a `jwt` field, and `"Signin success"`.
  - The test script will store `jwt` into collection variable `accessToken`.

- **Access Information**
  - Request: `Access Information`
  - Sends `GET {{baseUrl}}/user/me` with Bearer token `{{accessToken}}`.
  - Expect: 200 status and user data object.

All tests in Postman for these requests should show green check marks in the **Tests** section.

### 4. Run negative test cases

The collection includes multiple `TEST - ...` requests for:
- Missing body / fields.
- Invalid username / password / name formats.
- Duplicate username.
- Invalid credentials.
- Missing or invalid JWT.

For each `TEST - ...` request:
1. Select the request.
2. Click **Send**.
3. Verify all Postman tests pass (green).

---

## Testing with Newman (CLI, Optional)

You can also test via Newman (the Postman CLI).

1. Install Newman globally:

```bash
npm install -g newman
```

2. Run tests against your local server:

```bash
newman run assets/postman/collection.json --env-var baseUrl="http://localhost:8000"
```

You can also provide `username`, `password`, etc. as environment variables if needed.

---

## Original Task Description (From iGnosis)

What follows is the original problem statement for reference.

### Backend Task for Engineering Role
 