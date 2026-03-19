# 📚 Enterprise Email API - System Documentation

Welcome to the documentation for the upgraded **Lost But Found Email Microservice**. This document explains the new architecture, how to interact with the API, and how to extend the system with new email templates.

---

## 🏗️ 1. Architecture Overview

To support a massive scale (millions of users), the system has been refactored from a simple synchronous script into an asynchronous, distributed microservice using the following stack:

- **Flask**: The core web framework receiving HTTP requests.
- **Gunicorn**: The production-ready WSGI HTTP server replacing Flask's built-in development server.
- **Redis (Message Broker)**: An in-memory data structure store. When an email request comes in, it is instantly stored in a Redis queue rather than making the user wait.
- **Celery (Task Queue)**: A background worker process that constantly pulls pending emails from the Redis queue and handles the slow process of connecting to the SMTP server (like SendGrid or AWS SES) to dispatch them.
- **Docker & Docker Compose**: Containerizes the entire stack so the Web Server, Redis Broker, and Celery Worker run reliably in isolated Linux environments without cross-platform setup issues.

---

## 🔐 2. Security & Environment Variables

The system requires a `.env` file in the root directory. Below are the required variables:

```env
# --- SMTP Configuration ---
# Use a production transactional email provider (SendGrid, Mailgun, AWS SES)
MAIL_SERVER=smtp.sendgrid.net
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=apikey
MAIL_PASSWORD=your_secure_provider_password
MAIL_DEFAULT_SENDER=noreply@yourlostandfoundapp.com

# --- API Security ---
# This key MUST be included in the headers of any POST request
API_KEY=your-super-secret-production-key-12345

# --- Redis Queue Configuration ---
# Uses the docker service name "redis"
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

---

## 🚀 3. API Endpoints

### 🩺 Health Check
Check if the API and queue are online.

- **URL:** `/health`
- **Method:** `GET`
- **Auth Required:** No
- **Response:**
  ```json
  {
    "status": "online",
    "redis_queue": "configured",
    "sender_address": "noreply@yourlostandfoundapp.com"
  }
  ```

### 📨 Send Email (Asynchronous)
Dispatches an email by adding it to the background Celery/Redis queue.

- **URL:** `/send-email`
- **Method:** `POST`
- **Headers Required:**
  - `Content-Type: application/json`
  - `x-api-key: <your_API_KEY>`

#### Method A: Using a pre-built Template (Recommended)
This uses Jinja2 HTML files located in the `/templates` folder.

**Request Body:**
```json
{
  "to": "user@example.com",
  "template": "item_found",
  "data": {
    "user_name": "Sarah",
    "item_name": "Leather Wallet",
    "location": "Central Park",
    "claim_link": "https://myapp.com/claim/1234"
  }
}
```

#### Method B: Sending Raw Data (No Template)
If you just want to send a quick one-off text or raw HTML email.

**Request Body:**
```json
{
  "to": ["user1@example.com", "user2@example.com"],
  "subject": "System Maintenance Notice",
  "content": "The system will be down for 5 minutes.",
  "html": "<h1>System Maintenance</h1><p>Down for 5 mins.</p>"
}
```

#### Success Response (`202 Accepted`)
Because the task is handled in the background, the API instantly returns a queue confirmation:
```json
{
  "status": "queued",
  "message": "Email has been added to the background queue.",
  "task_id": "cdefab12-3456-7890-abcd-ef1234567890"
}
```

---

## 🎨 4. Creating New Templates

You can easily add new beautiful emails without changing Python code.

1. **Create an HTML file** inside the `templates/` folder (e.g., `welcome_user.html`).
2. **Add Jinja2 Variables** where you want dynamic data to appear:
   ```html
   <h1>Welcome to Lost But Found, {{ first_name }}!</h1>
   ```
3. **Trigger the email** from your main app by passing `"template": "welcome_user"` and providing `"first_name": "John"` inside the `"data"` JSON object.

---

## 🏃 5. How to Run Locally

Since this is a production-grade microservice relying on Redis, you must run it using Docker.

1. Install **Docker Desktop**.
2. Open a terminal in the project directory.
3. Run the following command to build and start all 3 services simultaneously:
   ```bash
   docker-compose up --build
   ```
4. The API will now be listening on `http://localhost:5000`. Stop the server at any time using `docker-compose down`.
