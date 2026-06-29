# Task/Project Management API (Trello-lite)

A REST API for managing boards and tasks with JWT-based authentication and
role-based access control. Built with Flask, Flask-SQLAlchemy, and
Flask-JWT-Extended.

## Tech Stack
- Python 3 + Flask (web framework)
- SQLAlchemy + SQLite (ORM + relational database)
- Flask-JWT-Extended (authentication)
- Werkzeug (password hashing)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

Server runs at `http://127.0.0.1:5000`

## API Endpoints

### Auth
| Method | Endpoint    | Description                  |
|--------|-------------|-------------------------------|
| POST   | /register   | Create a new user            |
| POST   | /login      | Get a JWT access token       |

**Register**
```json
POST /register
{ "username": "aman", "password": "test123", "role": "admin" }
```

**Login**
```json
POST /login
{ "username": "aman", "password": "test123" }
```
Returns an `access_token` — use it as `Authorization: Bearer <token>` on all routes below.

### Boards
| Method | Endpoint            | Description                |
|--------|---------------------|------------------------------|
| POST   | /boards              | Create a board              |
| GET    | /boards              | List your boards            |
| PUT    | /boards/<id>         | Update a board (owner only) |
| DELETE | /boards/<id>         | Delete a board (owner only) |

### Tasks
| Method | Endpoint                    | Description         |
|--------|------------------------------|----------------------|
| POST   | /boards/<board_id>/tasks     | Create a task        |
| GET    | /boards/<board_id>/tasks     | List tasks on a board|
| PUT    | /tasks/<id>                  | Update a task        |
| DELETE | /tasks/<id>                  | Delete a task        |

### Admin
| Method | Endpoint        | Description                          |
|--------|-----------------|----------------------------------------|
| GET    | /admin/users    | List all users (admin role only)       |

## How it works (so you can explain it in an interview)

1. **Password security**: passwords are never stored in plain text —
   `werkzeug.security.generate_password_hash` hashes them before saving.
2. **JWT auth**: on login, a signed token is issued containing the user's ID
   and role. `@jwt_required()` protects routes; `get_jwt_identity()` pulls
   the logged-in user's ID out of the token.
3. **Role-based access**: the `/admin/users` route reads the `role` claim
   from the token and rejects non-admins with a 403.
4. **Ownership checks**: `update_board`/`delete_board` confirm the
   requesting user is the board's owner before allowing changes — this is
   basic authorization, separate from authentication.
5. **Relational data**: `Board` and `Task` are linked via foreign keys
   (`board_id`), and `db.relationship(..., cascade="all, delete-orphan")`
   ensures deleting a board cleans up its tasks too.

## Suggested next steps to make this genuinely yours
- Add input validation (e.g. with `marshmallow` or manual checks)
- Add pagination to `GET /boards/<id>/tasks`
- Write a few tests with `pytest`
- Push to GitHub and deploy free on Render/Railway so you have a live URL
- Try swapping SQLite for PostgreSQL to learn a production-grade DB
