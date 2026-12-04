import json
import csv
import io

from pathlib import Path

# Chemin vers le fichier JSON
BASE_DIR = Path(__file__).resolve().parents[2]
PARTICIPANTS_FILE = BASE_DIR / "data" / "participants.json"

def load_participants():
    """
    Charge les participants depuis le fichier JSON.
    Retourne une liste de dictionnaires.
    """

    if not PARTICIPANTS_FILE.exists():
        return []

    with open(PARTICIPANTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    participants = data.get("participants", [])

    # Compatibilité avec l'ancien format :
    # ["Thomas", "Julie"]
    normalized_participants = []

    for participant in participants:

        if isinstance(participant, str):
            normalized_participants.append({
                "prenom": participant,
                "email": "",
                "telephone": ""
            })

        else:
            normalized_participants.append({
                "prenom": participant.get("prenom", ""),
                "email": participant.get("email", ""),
                "telephone": participant.get("telephone", "")
            })

    return normalized_participants


def save_participants(participants):
    """
    Sauvegarde la liste des participants dans le fichier JSON.
    """

    PARTICIPANTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    data = {
        "participants": participants
    }

    with open(PARTICIPANTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )



def add_participant(prenom, email="", telephone=""):
    participants = load_participants()

    if any(p["prenom"].casefold() == prenom.casefold()
           for p in participants):
        raise ValueError("Ce participant existe déjà.")

    participants.append({
        "prenom": prenom,
        "email": email,
        "telephone": telephone
    })

    save_participants(participants)



def remove_participant(prenom):
    """
    Supprime un participant à partir de son prénom.
    """

    participants = load_participants()

    updated_participants = [
        p for p in participants
        if p["prenom"].casefold() != prenom.casefold()
    ]

    if len(updated_participants) == len(participants):
        return False

    save_participants(updated_participants)

    return True


def import_participants(csv_content):
    """
    Importe des participants depuis un CSV.
    Colonnes attendues : prenom;email
    """

    csv_file = io.StringIO(csv_content)

    reader = csv.DictReader(
        csv_file,
        delimiter=";"
    )

    if not reader.fieldnames or not {"prenom", "email"}.issubset(
        set(reader.fieldnames)
    ):
        raise ValueError(
            "Le CSV doit contenir les colonnes prenom et email."
        )

    imported = 0

    for row in reader:

        prenom = (row.get("prenom") or "").strip()
        email = (row.get("email") or "").strip()
        telephone = (row.get("telephone") or "").strip()

        try:
            add_participant(prenom, email, telephone)
            imported += 1

        except ValueError:
            # Participant invalide ou déjà présent
            continue

    return imported
