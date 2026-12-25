# FastAPI Social Posts API

A REST API built with FastAPI and PostgreSQL. Users can register, log in, create posts and vote on them. I built it while learning backend development.

## Features

- JWT authentication (OAuth2 password flow)
- Password hashing with Argon2
- Create, read, update and delete posts
- Only the owner of a post can update or delete it
- Voting on posts, with a vote count in post responses
- Search and pagination on the post list
- Database migrations with Alembic
- CORS enabled

## Tech stack

| Area | Tool |
|---|---|
| Framework | FastAPI, Uvicorn |
| Database | PostgreSQL, psycopg 3 |
| ORM and migrations | SQLAlchemy 2, Alembic |
| Validation and settings | Pydantic 2, pydantic-settings |
| Auth | PyJWT, pwdlib |

## Project structure

```text
.
├── alembic/            # migration scripts
├── app/
│   ├── routes/         # auth, user, post, vote
│   ├── config.py       # settings read from .env
│   ├── database.py     # engine and session
│   ├── main.py         # app entry point
│   ├── models.py       # database tables
│   ├── oauth2.py       # JWT creation and verification
│   ├── schemas.py      # request and response models
│   └── utils.py        # password hashing
├── .env.example
├── alembic.ini
└── requirements.txt
```

## Getting started

### Prerequisites

- Python 3.10 or newer
- PostgreSQL running on the default port, 5432

### 1. Clone and install

```bash
git clone <your-repo-url>
cd <repo-folder>
python -m venv venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate
```

Then install the dependencies:

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Create an empty PostgreSQL database. Then copy `.env.example` to `.env` and fill in the values:

| Variable | Description |
|---|---|
| `DB_NAME` | Database name |
| `DB_USER` | Database user |
| `DB_PASSWORD` | Database password |
| `DB_PORT` | Database port (the app currently connects on 5432) |
| `HOST` | Database host, for example `localhost` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime in minutes |
| `SECRET_KEY` | Secret used to sign tokens |
| `ALGORITHM` | Signing algorithm, for example `HS256` |

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Create the tables

```bash
alembic upgrade head
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API endpoints

| Method | Path | Description | Auth |
|---|---|---|---|
| POST | `/login` | Get an access token | No |
| POST | `/users/` | Register a user | No |
| GET | `/users/` | List users | No |
| GET | `/users/{id}` | Get one user | No |
| GET | `/posts/` | List posts (`limit`, `skip`, `search`) | No |
| GET | `/posts/{id}` | Get one post | No |
| POST | `/posts/` | Create a post | Yes |
| PUT | `/posts/{id}` | Replace a post | Owner only |
| PATCH | `/posts/{id}` | Update part of a post | Owner only |
| DELETE | `/posts/{id}` | Delete a post | Owner only |
| POST | `/vote/` | Add (`dir: 1`) or remove (`dir: 0`) a vote | Yes |

`/login` takes form data, where `username` is the user's email. Send the token on protected routes:

```text
Authorization: Bearer <access_token>
```

## Database migrations

After changing `app/models.py`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

Review the generated file before applying it.

## Roadmap

- [ ] Automated tests
- [ ] Deployment
- [ ] CI/CD pipeline
