# 📧 Flask Email API

A simple, lightweight Flask API to send emails using SMTP (optimized for Gmail).

## 🚀 Features

- **POST `/send-email`**: Send plain text or HTML emails.
- **GET `/health`**: Check API status and verify if configuration is loaded.
- **Environment Driven**: Secure configuration using `.env` files.
- **Postman Compatible**: Ready-to-use with your favorite API client.

## 🛠️ Setup Instructions

### 1. Prerequisites

- Python 3.8+
- A Gmail account (or any SMTP provider)

### 2. Installation

Clone the project and set up a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file in the root directory (refer to `.env.example`):

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-google-app-password
MAIL_DEFAULT_SENDER=your-email@gmail.com
```

> **Note for Gmail users:** You must use an **App Password**. Regular passwords will be blocked by Google. [Generate one here](https://myaccount.google.com/apppasswords).

### 4. Running the API

```bash
python app.py
```

The server will start at `http://127.0.0.1:5000`.

## 📬 API Usage

### Send Email

**Endpoint:** `POST /send-email`  
**Content-Type:** `application/json`

**Request Body:**

```json
{
  "to": "recipient@example.com",
  "subject": "Hello from Flask!",
  "content": "This is the body of the email.",
  "html": "<h1>Hello!</h1><p>This is an HTML email.</p>"
}
```

### Health Check

**Endpoint:** `GET /health`  
Returns the status of the API and confirms if credentials are loaded.

## 🧪 Testing with Postman

1. Set method to `POST`.
2. Enter URL: `http://127.0.0.1:5000/send-email`.
3. Go to **Body** > **raw** > **JSON**.
4. Paste the JSON request body above.
5. Click **Send**.
