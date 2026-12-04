import secrets
from flask import url_for, render_template
from app.services.email import send_email

def generate_access_tokens(participants):
    access_tokens = {}

    for participant in participants:
        token = secrets.token_urlsafe(32)
        access_tokens[token] = participant

    return access_tokens


def get_gift_for_token(draw_data, token):
    giver = draw_data.get("access_tokens", {}).get(token)

    if giver is None:
        return None

    return draw_data.get("results", {}).get(giver)

def distribute_by_email(draw_data, participants):

    access_tokens = draw_data.get("access_tokens", {})

    statuses = []

    participants_by_name = {
        participant["prenom"]: participant
        for participant in participants
    }

    for token, giver in access_tokens.items():

        participant = participants_by_name.get(giver)

        if not participant or not participant.get("email"):
            statuses.append({
                "name": giver,
                "status": "missing_email"
            })
            continue

        link = url_for(
            "main.individual_result",
            token=token,
            _external=True
        )

        html = render_template(
            "emails/gift.html",
            name=giver,
            link=link
        )

        try:
            send_email(
                recipient=participant["email"],
                subject="Ton tirage Secret Santa est prêt ! 🎁",
                body=(
                    f"Bonjour {giver} !\n\n"
                    "Ton tirage Secret Santa est prêt.\n"
                    f"Découvre ton résultat ici : {link}"
                ),
                html=html
            )

            statuses.append({
                "name": giver,
                "status": "sent"
            })

        except Exception:
            statuses.append({
                "name": giver,
                "status": "error"
            })

    return statuses