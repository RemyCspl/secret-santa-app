from flask import current_app, render_template
from flask_mail import Message
from app import mail


def send_email(recipient, subject, body, html=None):

    message = Message(
        subject=subject,
        recipients=[recipient],
        body=body,
        html=html
    )

    mail.send(message)