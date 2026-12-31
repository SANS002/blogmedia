
# BlogMedia – Social Media Backend API

A RESTful social media backend built with **FastAPI and PostgreSQL**. The application provides user authentication, post management, voting functionality, email notifications, and webhook event handling.

## 1. Features

- User registration and login
- JWT-based authentication
- Password hashing
- Create, read, update, and delete posts
- User-specific post ownership
- Post voting functionality
- Email notifications using Resend
- Webhook integration for email delivery events
- Webhook signature verification using Svix
- Duplicate webhook event prevention (idempotency)
- PostgreSQL database integration
- Database migrations using Alembic
- Docker containerization
- GitHub Actions CI/CD

## 2. Technology Stack

- **Backend Framework:** FastAPI
- **Programming Language:** Python
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Authentication:** JWT
- **Password Hashing:** Passlib, bcrypt
- **Email Service:** Resend
- **Webhook Verification:** Svix
- **Database Migrations:** Alembic
- **API Documentation:** Swagger UI
- **Containerization:** Docker
- **CI/CD:** GitHub Actions

## 3. System Architecture

The application follows a modular backend architecture.

```mermaid
flowchart TD
    A[Client / API Request] --> B[FastAPI Application]

    B --> C[Authentication Router]
    B --> D[User Router]
    B --> E[Post Router]
    B --> F[Vote Router]
    B --> G[Webhook Router]

    C --> H[JWT Authentication]
    D --> I[User Management]
    E --> J[Post Management]
    F --> K[Vote Management]
    G --> L[Webhook Verification]

    I --> M[(PostgreSQL)]
    J --> M
    K --> M
    L --> M

    I --> N[Resend Email API]
    N --> O[Email Events]
    O --> G
```

### Application Flow

1. The client sends HTTP requests to the FastAPI application.
2. FastAPI routes requests to the appropriate router.
3. Authentication is handled using JWT tokens.
4. SQLAlchemy interacts with PostgreSQL.
5. Resend sends email notifications.
6. Resend webhook events are received and verified using Svix.
7. Verified webhook events are stored in PostgreSQL.

## 4. Database Design

The application uses PostgreSQL with four main tables:

- `users`
- `posts`
- `votes`
- `email_webhook_events`

### Database Design Diagram

The following screenshot illustrates the database schema, primary keys, foreign keys, and relationships between the tables.

![BlogMedia Database Design](docs/images/db_design_screenshot.png)

### 4.1 Users Table

Stores registered user information.

- `id`: Primary key.
- `email`: Unique user email.
- `password`: Hashed password.
- `created_at`: Account creation timestamp.

**Purpose:** Stores user accounts and authentication information.

### 4.2 Posts Table

Stores posts created by users.

- `id`: Primary key.
- `title`: Post title.
- `content`: Post content.
- `published`: Publication status.
- `created_at`: Post creation timestamp.
- `owner_id`: Foreign key referencing `users.id`.

**Relationship:** Each post belongs to one user. A user can create multiple posts.

### 4.3 Votes Table

Stores voting information for posts.

- `user_id`: Foreign key referencing `users.id`.
- `post_id`: Foreign key referencing `posts.id`.
- **Primary Key:** Composite primary key (`user_id`, `post_id`).

**Relationship:** A user can vote on multiple posts, and a post can receive votes from multiple users.

The composite primary key prevents the same user from voting multiple times on the same post.

### 4.4 Email Webhook Events Table

Stores email event information received through Resend webhooks.

- `id`: Primary key.
- `webhook_id`: Unique webhook event ID.
- `event_type`: Type of email event.
- `email_id`: Email identifier (nullable).
- `payload`: Complete webhook event payload stored as JSON.
- `created_at`: Event creation timestamp.

**Purpose:**

- Stores email delivery events.
- Maintains webhook event history.
- Prevents duplicate event processing using a unique webhook ID.
- Stores the original event payload for future reference.

## 5. Functional Workflow

### 5.1 User Registration

1. The client submits an email and password.
2. The backend validates the input.
3. The password is hashed before storage.
4. A new user record is created in PostgreSQL.
5. A welcome email is sent through Resend.

### 5.2 User Login

1. The user submits login credentials.
2. The backend retrieves the user using the email address.
3. The submitted password is verified against the stored password hash.
4. A JWT access token is generated.
5. The token is returned to the client.

### 5.3 Post Management

Authenticated users can:

- Create new posts.
- Retrieve posts.
- Retrieve individual posts.
- Update their own posts.
- Delete their own posts.

Post ownership is maintained through the `owner_id` foreign key.

### 5.4 Voting System

1. An authenticated user selects a post.
2. The backend checks whether the post exists.
3. The backend checks whether the user has already voted.
4. The vote is inserted or removed based on the request.
5. The database maintains vote uniqueness through the composite primary key.

### 5.5 Email and Webhook Integration

1. User registration triggers a welcome email through Resend.
2. Resend processes the email.
3. Resend sends event notifications to the webhook endpoint.
4. The backend receives the raw webhook request.
5. Svix verifies the webhook signature.
6. The event payload is validated.
7. The webhook ID is checked to prevent duplicate processing.
8. The verified event is stored in PostgreSQL.

**Webhook Endpoint:**

`POST /webhooks/resend`

**Example events:** `email.delivered`, `email.bounced`.

## 6. API Router Structure

- **auth:** User authentication and JWT token generation.
- **user:** User registration and user management.
- **post:** Post CRUD operations.
- **vote:** Post voting operations.
- **webhook:** Resend webhook event processing.

API documentation is available through Swagger UI at `/docs`.

## 7. Database Migrations

Alembic is used to manage database schema changes.

Migration commands:

```bash
alembic revision --autogenerate -m "migration message"
alembic upgrade head
alembic current
alembic history
```

This provides version-controlled database schema management.

## 8. Docker Implementation

The backend is containerized using Docker.

### Build Docker Image

Run inside the backend directory:

```bash
docker build -t blogmedia-api .
```

### Run Docker Container

```bash
docker run -d --name blogmedia-container -p 8000:8000 --env-file .env blogmedia-api
```

### View Container Logs

```bash
docker logs blogmedia-container
```

### Stop Container

```bash
docker stop blogmedia-container
```

### Remove Container

```bash
docker rm blogmedia-container
```

The Docker container runs the FastAPI application using Uvicorn.

## 9. Project Structure

```text
blogmedia/
│
├── backend/
│   ├── alembic/
│   │   └── versions/
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── vote.py
│   │   └── webhook.py
│   │
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── utils.py
│   ├── oauth2.py
│   ├── email_service.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   └── .env.example
│
├── docs/
│   └── images/
│       └── db_design_screenshot.png
│
├── .github/
│   └── workflows/
│
├── .gitignore
└── README.md
```

## 10. Environment Configuration

Create a `.env` file inside the backend directory.

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
EXPIRE_MINUTES=30

DATABASE_URL=your_database_url

RESEND_API_KEY=your_resend_api_key
RESEND_WEBHOOK_SECRET=your_resend_webhook_secret

CORS_ORIGINS=http://localhost:3000
```

**Important:** Never commit `.env` or expose API keys, database passwords, JWT secrets, or webhook signing secrets in a public repository.

Use `.env.example` to document the required environment variables.

## 11. Run Locally

Clone the repository:

```bash
git clone https://github.com/SANS002/blogmedia.git
```

Navigate to the backend directory:

```bash
cd blogmedia/backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the `.env` file with your credentials.

Run database migrations:

```bash
alembic upgrade head
```

Start the application:

```bash
uvicorn main:app --reload
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

## 12. Key Engineering Concepts

This project demonstrates practical implementation of:

- REST API development using FastAPI.
- Relational database design and foreign key relationships.
- SQLAlchemy ORM and database transactions.
- JWT-based authentication and password hashing.
- CRUD operations and authorization.
- Composite primary keys and database constraints.
- Third-party API integration.
- Webhook signature verification.
- Idempotent webhook event processing.
- Database migration management using Alembic.
- Docker-based application containerization.
- Environment-based configuration and secret management.

## 13. Future Improvements

- Deploy the API to a cloud hosting platform.
- Add automated unit and integration tests.
- Improve API monitoring and logging.
- Add pagination and filtering for posts.
- Add rate limiting and additional security controls.

---

**Project:** BlogMedia – Social Media Backend API

**Status:** Backend development and local Docker setup completed. Production deployment and final API testing are separate next steps.
