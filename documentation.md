Endpoints
1. Health Check

Endpoint: /health
Method: GET

Description:
Checks if the API is running and verifies whether required environment configurations are loaded.

Response:

{
  "status": "online",
  "config_loaded": true,
  "sender": "your-email@example.com"
}

status (string): "online" if API is running.

config_loaded (boolean): true if MAIL_USERNAME and MAIL_PASSWORD are set.

sender (string): Default sender email address used for outgoing emails.

2. Send Email

Endpoint: /send-email
Method: POST
Content-Type: application/json

Description:
Sends an email through the configured SMTP server. Supports both plain text and HTML emails.

Request Body:

{
  "to": "recipient@example.com",
  "subject": "Email Subject",
  "content": "Email body content",
  "html": "<p>Email body content in HTML</p>"
}

Fields:

Field	Type	Required	Description
to	string | array	Yes (if recipients not provided)	Recipient email address(es).
recipients	string | array	Yes (if to not provided)	Alternative field for recipients.
subject	string	No	Email subject. Defaults to "No Subject".
content	string	Yes (if body not provided)	Plain text email body.
body	string	Yes (if content not provided)	Alternative to content.
html	string	No	HTML-formatted email body (optional).

Example:

{
  "to": ["user1@example.com", "user2@example.com"],
  "subject": "Welcome!",
  "content": "Hello, this is a test email.",
  "html": "<h1>Hello, this is a test email.</h1>"
}

Responses:

200 OK – Email sent successfully

{
  "status": "success",
  "message": "Email sent successfully!"
}

400 Bad Request – Missing required fields

{
  "error": "Missing required fields: 'to' (or 'recipients') and 'content' (or 'body')"
}

500 Internal Server Error – SMTP or server error

{
  "status": "error",
  "message": "Error message from server"
}
Environment Variables
Variable	Description	Default / Notes
MAIL_SERVER	SMTP server hostname	smtp.gmail.com
MAIL_PORT	SMTP server port	587
MAIL_USE_TLS	Enable TLS? (true / false)	true
MAIL_USERNAME	Email address used to send emails	Required
MAIL_PASSWORD	Password or app-specific password for the email account	Required
MAIL_DEFAULT_SENDER	Default sender email	Defaults to MAIL_USERNAME
Notes

Multiple recipients can be provided as an array:

{
  "to": ["user1@example.com", "user2@example.com"]
}

Plain text (content / body) is required. HTML (html) is optional.

If both to and recipients are provided, to takes precedence. 