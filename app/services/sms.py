
import requests
from flask import current_app, url_for
from app.services.participants import load_participants


def send_sms(phone_number, message):
    api_key = current_app.config.get("TEXTBEE_API_KEY")
    device_id = current_app.config.get("TEXTBEE_DEVICE_ID")
    base_url = current_app.config.get("TEXTBEE_BASE_URL")

    if not api_key or not device_id:
        raise ValueError("Configuration TextBee incomplète.")

    url = f"{base_url}/gateway/send-sms"

    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "recipients": [phone_number],
        "message": message,
        "deviceId": device_id
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=20
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            "Impossible d'envoyer le SMS via TextBee."
        ) from error

def distribute_by_sms(draw_data):
    participants = load_participants()
    access_tokens = draw_data.get("access_tokens", {})

    statuses = []

    for token, giver in access_tokens.items():

        participant = next(
            (
                p for p in participants
                if p["prenom"].casefold() == giver.casefold()
            ),
            None
        )

        if participant is None:
            statuses.append({
                "prenom": giver,
                "status": "error",
                "message": "Participant introuvable"
            })
            continue

        telephone = participant.get("telephone", "").strip()

        if not telephone:
            statuses.append({
                "prenom": giver,
                "status": "missing_phone",
                "message": "Numéro de téléphone manquant"
            })
            continue

        gift_url = url_for(
            "main.individual_result",
            token=token,
            _external=True
        )

        message = (
            f"Bonjour {giver} ! Ton Secret Santa est prêt 🎁 "
            f"Découvre la personne à qui tu dois offrir un cadeau : "
            f"{gift_url}"
        )

        try:
            response = send_sms(telephone, message)

            statuses.append({
                "prenom": giver,
                "status": "sent",
                "message": "SMS accepté par TextBee",
                "batch_id": response.get("data", {}).get("smsBatchId")
            })

        except Exception:
            statuses.append({
                "prenom": giver,
                "status": "error",
                "message": "Erreur lors de l'envoi"
            })

    return statuses