# FastAPI URL Shortener

A URL Shortening REST API built using **Python, FastAPI, SQLAlchemy, and MySQL**. This project allows users to convert long URLs into short, shareable links, redirect visitors to original URLs, track link clicks, and configure URL expiration dates.

## Features

- **URL Shortening:** Generate unique short codes for long URLs.
- **URL Redirection:** Redirect short URLs to their original destinations.
- **Click Analytics:** Track the number of clicks on each shortened URL.
- **URL Expiration:** Set an expiration date and time for shortened URLs.
- **Unique Code Generation:** Handle short-code collisions with retry logic (Generates, checks and then sends unique short code. retries this again and again).
- **Atomic Click Counter:** Increment click counts using database-level updates.
- **Database Integration:** Store URL information using MySQL and SQLAlchemy.
- **API Documentation:** Interactive API documentation using Swagger UI.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | ORM and database operations |
| MySQL | Relational database |
| Pydantic | Request validation and response schemas |
| PyMySQL | MySQL database connectivity |
| Uvicorn | ASGI server |
| Python-dotenv | Environment variable management |

## Project Structure

```text
url-shortener/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── config.py
├── utils.py
├── requirements.txt
├── .env
├── .gitignore
│
└── tests/
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/pratikalle/fastapi-url-shortener.git
```

Navigate to the project directory:

```bash
cd fastapi-url-shortener
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

Replace the database credentials with your MySQL configuration.

### 5. Run the application

```bash
uvicorn main:app --reload
```

To test locally:
```text
http://localhost:8000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Application health check |
| POST | `/api/shorten` | Create a shortened URL |
| GET | `/{shortCode}` | Redirect to original URL |
| GET | `/api/analytics/{shortCode}` | Retrieve click analytics |
| GET | `/db-check` | Check database connectivity |

## API Usage

### Create a Short URL

**Endpoint:**

```http
POST /api/shorten
```

**Request Body:**

```json
{
  "original_url": "https://www.google.com",
  "expires_at": "10-12-2026 11:05 PM"
}
```

The `expires_at` field is optional.

**Sample Response:**

```json
{
  "original_url": "https://www.google.com/",
  "short_code": "aB123",
  "short_url": "http://localhost:8000/aB123",
  "clicks": 0,
  "expires_at": "2026-12-10T23:05:00"
}
```

### Redirect to Original URL

```http
GET /{shortCode}
```

Redirects the visitor to the original URL if the short link exists and has not expired.

### Retrieve URL Analytics

```http
GET /api/analytics/{shortCode}
```

**Sample Response:**

```json
{
  "short_code": "aB123",
  "original_url": "https://www.google.com/",
  "clicks": 5
}
```

## Interactive API Documentation

FastAPI automatically generates Swagger UI documentation.

Once the application is running, visit:

```text
http://localhost:8000/docs
```

You can test the API endpoints directly through the browser.

## Database

The application uses MySQL to persist URL information.

The `urls` table stores:

- ID
- Original URL
- Short code
- Click count
- Creation timestamp
- Expiration timestamp

SQLAlchemy handles database interactions and table creation.

---

**Developed using Python, FastAPI, and MySQL.**
