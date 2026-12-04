
import json
from pathlib import Path

from app.services.participants import load_participants


BASE_DIR = Path(__file__).resolve().parents[2]
RESTRICTIONS_FILE = BASE_DIR / "data" / "restrictions.json"


def load_restrictions():
    """Charge les restrictions depuis le fichier JSON."""

    if not RESTRICTIONS_FILE.exists():
        return {}

    with open(RESTRICTIONS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("restrictions", {})


def save_restrictions(restrictions):
    """Enregistre les restrictions dans le fichier JSON."""

    RESTRICTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "restrictions": restrictions
    }

    with open(RESTRICTIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def add_restriction(giver, forbidden):
    """Empêche un participant de tirer une personne donnée."""

    participants = load_participants()

    participant_names = [
        participant["prenom"]
        for participant in participants
    ]

    # Vérification de l'existence des participants
    giver_name = next(
        (name for name in participant_names
         if name.casefold() == giver.casefold()),
        None
    )

    forbidden_name = next(
        (name for name in participant_names
         if name.casefold() == forbidden.casefold()),
        None
    )

    if giver_name is None or forbidden_name is None:
        raise ValueError("Un ou plusieurs participants sont introuvables.")

    if giver_name == forbidden_name:
        raise ValueError("Un participant ne peut pas s'interdire lui-même.")

    restrictions = load_restrictions()

    if forbidden_name in restrictions.get(giver_name, []):
        raise ValueError("Cette restriction existe déjà.")

    restrictions.setdefault(giver_name, []).append(forbidden_name)

    save_restrictions(restrictions)


def remove_restriction(giver, forbidden):
    """Supprime une restriction existante."""

    restrictions = load_restrictions()

    if giver not in restrictions or forbidden not in restrictions[giver]:
        return False

    restrictions[giver].remove(forbidden)

    if not restrictions[giver]:
        del restrictions[giver]

    save_restrictions(restrictions)

    return True
