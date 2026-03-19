from flask import Flask, request, jsonify, render_template
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv
from functools import wraps
from celery import Celery
import logging

# Set up Production-Grade Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('EmailAPI')

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Flask-Mail configuration (Expects production provider like SendGrid, AWS SES)
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'true').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))

# Security Configuration
API_KEY = os.getenv('API_KEY', 'default-dev-secret-key')

# Celery Redis Configuration for Asynchronous Task Queues
app.config['CELERY_BROKER_URL'] = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
app.config['CELERY_RESULT_BACKEND'] = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')

mail = Mail(app)

# --- CELERY SETUP (BACKGROUND WORKERS) ---
def make_celery(app):
    """Integrates Celery with Flask to handle emails in the background."""
    celery = Celery(
        app.import_name,
        backend=app.config['CELERY_RESULT_BACKEND'],
        broker=app.config['CELERY_BROKER_URL']
    )
    celery.conf.update(app.config)
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    celery.Task = ContextTask
    return celery

celery_app = make_celery(app)

@celery_app.task(bind=True, max_retries=3)
def send_async_email(self, subject, recipients, body, html):
    """
    Background task to send email. 
    If it fails (e.g., SMTP server is down), it will retry up to 3 times.
    """
    try:
        msg = Message(
            subject=subject,
            recipients=recipients,
            body=body,
            html=html
        )
        mail.send(msg)
        logger.info(f"✅ Successfully sent email to {recipients}")
        return {"status": "success", "recipients": recipients}
    except Exception as e:
        logger.error(f"❌ Failed to send email to {recipients}. Error: {str(e)}")
        # If it fails, retry in 60 seconds
        raise self.retry(exc=e, countdown=60)

# --- SECURITY MIDDLEWARE ---
def require_api_key(f):
    """Decorator to protect endpoints with an API Key."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        provided_key = request.headers.get('x-api-key')
        if provided_key and provided_key == API_KEY:
            return f(*args, **kwargs)
        else:
            logger.warning(f"Unauthorized access attempt from IP: {request.remote_addr}")
            return jsonify({"error": "Unauthorized. Invalid or missing 'x-api-key' header."}), 401
    return decorated_function

# --- ENDPOINTS ---
@app.route('/health', methods=['GET'])
def health_check():
    """System health monitor."""
    return jsonify({
        "status": "online",
        "redis_queue": "configured",
        "sender_address": app.config['MAIL_DEFAULT_SENDER']
    }), 200

@app.route('/send-email', methods=['POST'])
@require_api_key
def send_email():
    """
    Production Email Endpoint.
    Expects JSON body:
    {
        "to": "user@example.com",
        "template": "item_found",
        "data": {
            "user_name": "Sarah",
            "item_name": "Backpack",
            "location": "Main Lobby"
        }
    }
    """
    req_data = request.get_json()

    if not req_data:
        return jsonify({"error": "No JSON payload provided."}), 400

    recipients = req_data.get('to') or req_data.get('recipients')
    template_name = req_data.get('template')
    template_data = req_data.get('data', {})
    
    # Fallback to simple text if no template is provided
    subject = req_data.get('subject', 'Update from Lost & Found')
    body = req_data.get('content') or req_data.get('body')
    html = req_data.get('html')

    if not recipients:
        return jsonify({"error": "Missing required field: 'to'"}), 400

    if isinstance(recipients, str):
        recipients = [recipients]

    # Render Template if one is provided
    if template_name:
        try:
            html = render_template(f"{template_name}.html", **template_data)
            # Generate a plain-text fallback
            body = f"Please view this email in a client that supports HTML. Template: {template_name}"
            # Extract subject from templates later if needed, hardcode for now or pass in JSON
            if 'subject' in template_data:
                subject = template_data['subject']
        except Exception as e:
            logger.error(f"Template rendering failed: {str(e)}")
            return jsonify({"error": f"Failed to render template '{template_name}'. Does it exist in the templates/ folder?"}), 400

    if not body and not html:
         return jsonify({"error": "Must provide either 'content', 'html', or a valid 'template'."}), 400

    # Push task to Background Queue (Redis -> Celery)
    # This prevents the API from freezing while waiting for the SMTP server.
    task = send_async_email.delay(subject, recipients, body, html)

    logger.info(f"Email task queued (Task ID: {task.id}) for {recipients}")

    return jsonify({
        "status": "queued",
        "message": "Email has been added to the background queue.",
        "task_id": str(task.id)
    }), 202

if __name__ == '__main__':
    # For local development only. Production should use Gunicorn.
    app.run(host='0.0.0.0', port=5000)
