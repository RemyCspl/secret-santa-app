import json
from pathlib import Path
import csv
import io

DATA_FILE = Path("data/participants.json")


def load_participants():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("participants", [])


def save_participants(participants):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "participants": participants
    }

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def add_participant(name):
    name = name.strip()

    if not name:
        raise ValueError("Le prénom ne peut pas être vide.")

    participants = load_participants()

    if any(p.casefold() == name.casefold() for p in participants):
        raise ValueError("Ce participant existe déjà.")

    participants.append(name)
    save_participants(participants)

    return participants


def remove_participant(name):
    participants = load_participants()

    updated = [
        p for p in participants
        if p.casefold() != name.casefold()
    ]

    if len(updated) == len(participants):
        raise ValueError("Participant introuvable.")

    save_participants(updated)

    return updated

def import_participants(csv_content):
    reader = csv.DictReader(
        io.StringIO(csv_content),
        delimiter=";"
    )

    if not reader.fieldnames or "prenom" not in reader.fieldnames:
        raise ValueError("Le CSV doit contenir une colonne prenom.")

    participants = load_participants()
    existing = {p.casefold() for p in participants}

    added = 0

    for row in reader:
        name = (row.get("prenom") or "").strip()

        if name and name.casefold() not in existing:
            participants.append(name)
            existing.add(name.casefold())
            added += 1

    save_participants(participants)

    return added
