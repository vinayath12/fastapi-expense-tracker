# Expense Tracker API

A RESTful Expense Tracker API built using **Python, FastAPI, and PostgreSQL**. This project provides secure user authentication and transaction management, with Docker support for containerized development.

## Features

- **User Authentication:** User registration and login using JWT authentication.
- **Password Security:** Secure password hashing using Argon2.
- **Transaction Management:** Create, retrieve, update, partially update, and delete transactions.
- **User-specific Data:** Authenticated users can access and manage their own transactions.
- **Filtering and Pagination:** Filter transactions by type, category, and date, with pagination support.
- **Transaction Summary:** Retrieve transaction summary information.
- **Database Management:** SQLAlchemy ORM and Alembic database migrations.
- **Exception Handling:** Centralized exception handling and custom exceptions.
- **Logging:** Application logging and request-processing middleware.
- **Automated Testing:** Pytest-based test suite.
- **Containerization:** Docker and Docker Compose support.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| API Documentation | Swagger UI / OpenAPI |

## Project Structure

```text
expense_tracker/
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── dependency.py
│   │   ├── jwt.py
│   │   ├── logging.py
│   │   └── security.py
│   ├── database/
│   │   ├── base.py
│   │   └── database.py
│   ├── models/
│   │   ├── transactions.py
│   │   └── users.py
│   ├── routers/
│   │   ├── auth.py
│   │   └── transactions.py
│   ├── schemas/
│   │   ├── transactions.py
│   │   └── users.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_transactions.py
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── .env.example
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL
- Git

For containerized setup:
- Docker Desktop or Docker Engine
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/expense-tracker-api.git
cd expense-tracker-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your environment file:

```bash
cp .env.example .env
```

Configure the database connection and JWT secret in `.env`.

Example:

```env
DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/expense_tracker_db
JWT_SECRET_KEY=your_secure_secret_key
```

Use your own secure credentials.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

## Docker Setup

The project supports containerized execution using Docker Compose.

### 1. Configure environment variables

Create your `.env` file:

```bash
cp .env.example .env
```

Configure the Docker PostgreSQL variables:

```env
POSTGRES_DB=expense_tracker_db
POSTGRES_USER=expense_user
POSTGRES_PASSWORD=your_secure_password
JWT_SECRET_KEY=your_secure_secret_key
```

The Docker Compose configuration supplies the container-specific database connection URL to the API service.

### 2. Build and start containers

```bash
docker compose up --build -d
```

### 3. Apply database migrations

```bash
docker compose exec api alembic upgrade head
```

### 4. Verify running containers

```bash
docker compose ps
```

### 5. View application logs

```bash
docker compose logs -f api
```

### 6. Stop containers

```bash
docker compose down
```

The PostgreSQL data is stored in a named Docker volume, allowing it to persist when containers are stopped or recreated.

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate and obtain an access token |

### Transactions

| Method | Endpoint | Description |
|---|---|---|
| POST | `/transactions` | Create a transaction |
| GET | `/transactions` | Retrieve transactions |
| GET | `/transactions/{id}` | Retrieve a transaction by ID |
| PUT | `/transactions/{id}` | Update a transaction |
| PATCH | `/transactions/{id}` | Partially update a transaction |
| DELETE | `/transactions/{id}` | Delete a transaction |

Authenticated transaction endpoints require a valid JWT access token.

Refer to the interactive Swagger documentation for request schemas, query parameters, and response details.

## Testing

Run the automated test suite using:

```bash
python -m pytest -v
```

## Database Design

The application uses two primary entities:

- **Users:** Stores user account information and authentication details.
- **Transactions:** Stores income and expense records associated with individual users.

Each transaction belongs to a user through a foreign-key relationship.

## Future Enhancements

- Cloud deployment
- AI-powered expense analysis
- Expense categorization
- Additional reporting and analytics

## Author

Developed as a practical Python backend project to demonstrate REST API development, authentication, relational database management, automated testing, and containerization.
