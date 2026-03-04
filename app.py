from flask import Flask, request, jsonify
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Flask-Mail configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'true').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))

mail = Mail(app)

@app.route('/health', methods=['GET'])
def health_check():
    """Verify that the API is running and configuration is loaded."""
    config_loaded = all([
        app.config['MAIL_USERNAME'],
        app.config['MAIL_PASSWORD']
    ])
    return jsonify({
        "status": "online",
        "config_loaded": config_loaded,
        "sender": app.config['MAIL_DEFAULT_SENDER']
    })

@app.route('/send-email', methods=['POST'])
def send_email():
    """
    Endpoint to send an email.
    Expects JSON body:
    {
        "to": "recipient@example.com",
        "subject": "Email Subject",
        "content": "Email body content"
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON data provided"}), 400

    # Supporting both 'recipients' and a simpler 'to' field
    recipients = data.get('to') or data.get('recipients')
    subject = data.get('subject', 'No Subject')
    body = data.get('content') or data.get('body')
    html = data.get('html')

    if not recipients or not body:
        return jsonify({"error": "Missing required fields: 'to' (or 'recipients') and 'content' (or 'body')"}), 400

    if isinstance(recipients, str):
        recipients = [recipients]

    try:
        print(f"Attempting to send email from {app.config['MAIL_USERNAME']} to {recipients}...")
        msg = Message(
            subject=subject,
            recipients=recipients,
            body=body,
            html=html
        )
        mail.send(msg)
        print("Email sent successfully!")
        return jsonify({"status": "success", "message": "Email sent successfully!"}), 200
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
