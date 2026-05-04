# URL Shortener Microservices

Production-style FastAPI project built for a cloud systems course and cleaned up for portfolio use. The repository contains two collaborating microservices:

- `auth_service`: manages user registration, password updates, and JWT-based login
- `url_shortener`: creates, updates, deletes, lists, and resolves short URLs

## Why This Project

This project demonstrates:

- microservice decomposition with separate API boundaries
- token-based authentication using JWT
- PostgreSQL-backed persistence with SQLAlchemy
- containerized local development with Docker Compose
- integration-style API testing with `pytest` and `requests`

## Architecture

```text
Client
  |
  +--> Auth Service (FastAPI, port 8001)
  |      - register user
  |      - login and issue JWT
  |
  +--> URL Shortener Service (FastAPI, port 8000)
         - protected CRUD endpoints
         - public redirect/resolve endpoint

Both services use PostgreSQL and are orchestrated with Docker Compose.
```

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- PostgreSQL
- Docker Compose
- JWT authentication
- Pytest

## Quick Start

### Run with Docker Compose

1. Create the local environment file:

   ```bash
   cp .env.example .env
   ```

2. Build and start the stack:

   ```bash
   docker compose up --build
   ```

3. Open the services:

   - URL shortener API: `http://localhost:8000`
   - Auth service API: `http://localhost:8001`
   - URL shortener docs: `http://localhost:8000/utils/docs`
   - Auth service docs: `http://localhost:8001/utils/docs`

4. Stop the stack:

   ```bash
   docker compose down
   ```

5. Remove persisted database data if needed:

   ```bash
   docker compose down -v
   ```

### Run Services Locally

1. Start PostgreSQL only:

   ```bash
   docker compose up -d db
   ```

2. Run the URL shortener service:

   ```bash
   cd url_shortener
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```

3. Run the auth service in a second terminal:

   ```bash
   cd auth_service
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8001
   ```

## Environment Variables

The included `.env.example` defines the required values:

```env
DB_NAME=shortener
DB_USER=postgres
DB_PASSWORD=postgres
DB_PORT=5432
SECRET_KEY=...
```

`SECRET_KEY` is shared by both services so the URL shortener can validate tokens issued by the auth service.
The example file also includes optional host-specific fallback variables for running the services outside Docker without a prebuilt `DATABASE_URL`.

## Example Workflow

1. Register a user:

   ```bash
   curl -X POST http://localhost:8001/users \
     -H "Content-Type: application/json" \
     -d '{"username":"alice","password":"mypassword"}'
   ```

2. Log in and get a JWT:

   ```bash
   curl -X POST http://localhost:8001/users/login \
     -H "Content-Type: application/json" \
     -d '{"username":"alice","password":"mypassword"}'
   ```

3. Create a shortened URL with the returned token:

   ```bash
   curl -X POST http://localhost:8000/ \
     -H "Authorization: Bearer <JWT>" \
     -H "Content-Type: application/json" \
     -d '{"value":"https://example.com"}'
   ```

4. Resolve a short URL publicly:

   ```bash
   curl http://localhost:8000/<SHORT_CODE>
   ```

## API Summary

### Auth Service

| Method | Endpoint | Description | Status codes |
| --- | --- | --- | --- |
| `POST` | `/users` | Register a user | `201`, `409` |
| `PUT` | `/users` | Change password | `200`, `403` |
| `POST` | `/users/login` | Authenticate and issue JWT | `200`, `403` |

### URL Shortener Service

| Method | Endpoint | Description | Status codes |
| --- | --- | --- | --- |
| `GET` | `/` | List the authenticated user's URLs | `200`, `403` |
| `POST` | `/` | Create a short URL | `201`, `400`, `403` |
| `GET` | `/{id}` | Resolve a short URL | `301`, `404` |
| `PUT` | `/{id}` | Update an existing short URL | `200`, `400`, `403`, `404` |
| `DELETE` | `/{id}` | Delete a short URL | `204`, `403`, `404` |
| `DELETE` | `/` | Clear all stored mappings | `403`, `404` |

## API Documentation

- URL shortener Swagger UI: `http://localhost:8000/utils/docs`
- URL shortener ReDoc: `http://localhost:8000/utils/redoc`
- URL shortener OpenAPI schema: `http://localhost:8000/utils/openapi.json`
- Auth service Swagger UI: `http://localhost:8001/utils/docs`
- Auth service ReDoc: `http://localhost:8001/utils/redoc`
- Auth service OpenAPI schema: `http://localhost:8001/utils/openapi.json`

## Testing

The repository includes an integration-style test suite in `auth_service/tests`. These tests expect:

- PostgreSQL to be running
- the auth service on `http://localhost:8001`
- the URL shortener service on `http://localhost:8000`

Run them with:

```bash
cd auth_service
pytest tests -v
```

## Repository Structure

```text
.
├── auth_service/
│   ├── app/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── url_shortener/
│   ├── app/
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
├── .env.example
└── README.md
```

## Notes

This repository started as a course assignment and was later cleaned up to serve as a portfolio project. The focus here is clear service boundaries, API behavior, and reproducible local setup.
