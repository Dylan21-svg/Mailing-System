# 🏢 Enterprise Email API (Lost But Found)

A production-grade, asynchronous email service built specifically for the "Lost But Found" application. Designed to handle millions of requests simultaneously using **Celery**, **Redis**, and **Docker**.

## 🚀 Key Upgrades for Production
- **🔐 API Key Protection**: Endpoints are secured to prevent unauthorized spamming.
- **⚡ Asynchronous Sending (Celery Worker):** The API returns immediately while a background worker connects to the SMTP server. The server won't freeze, even if 10,000 lost items are reported at once.
- **🎨 HTML Templating (Jinja2):** Pass dynamic variables (like `user_name` or `item_name`) right into beautiful, pre-built email templates.
- **🐳 Dockerized Orchestration:** The Web API, Redis Queue, and Celery Worker are perfectly synced via Docker Compose.

---

## 🛠️ Step 1: Environment Setup

Create an `.env` file in the root directory (copy `.env.example`):

```env
# Transactional Email Provider (e.g., SendGrid, AWS SES)
MAIL_SERVER=smtp.sendgrid.net
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=apikey
MAIL_PASSWORD=your_secure_provider_password
MAIL_DEFAULT_SENDER=noreply@yourlostandfoundapp.com

# Critical: Security Key to prevent unauthorized access
API_KEY=your-super-secret-production-key-12345
```

---

## 🐳 Step 2: Running in Production (Docker)

To run this at massive scale, do **not** use the default Python command. You need Docker Desktop installed on your machine or server.

Open your terminal in this directory and execute:
```bash
docker-compose up --build -d
```
*This command starts:*
1. **Redis Server**: Acts as the message broker holding emails in a queue.
2. **Flask API (Gunicorn)**: The web server listening dynamically on port `5000`.
3. **Celery Worker**: Constantly pulling emails from Redis and actually dispatching them to SMTP.

---

## 📬 Step 3: Architecture Usage

### Secure Endpoint
**POST** `http://localhost:5000/send-email`

**Required Header:**
`x-api-key: your-super-secret-production-key-12345`

### Payload Examples

**Example A: Using a pre-built Template (e.g. `item_found.html`)**
```json
{
  "to": "owner@example.com",
  "template": "item_found",
  "data": {
    "user_name": "Goddy",
    "item_name": "Leather Wallet",
    "location": "Central Park",
    "claim_link": "https://myapp.com/claim/9876"
  }
}
```

**Example B: Simple Raw Message Payload**
```json
{
  "to": ["user1@example.com", "user2@example.com"],
  "subject": "Platform Maintenance",
  "content": "The Lost and Found app will be down for 10 minutes tonight."
}
```

### Response (202 Accepted)
Because the request is handled in the background, you'll instantly get:
```json
{
  "status": "queued",
  "message": "Email has been added to the background queue.",
  "task_id": "cdefab12-3456-7890-abcd-ef1234567890"
}
```

## 🎨 Modifying Templates
All beautiful HTML designs live inside the `/templates` folder. You can create as many as you want (e.g., `welcome_user.html`, `password_reset.html`) and refer to them via the `"template"` parameter in your JSON.
