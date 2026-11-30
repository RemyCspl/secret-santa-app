from flask import current_app
from werkzeug.security import check_password_hash


def authenticate(username, password):

    admin_username = current_app.config["ADMIN_USERNAME"]
    password_hash = current_app.config["ADMIN_PASSWORD_HASH"]

    if not password_hash:
        return False

    if username != admin_username:
        return False

    return check_password_hash(
        password_hash,
        password
    )
