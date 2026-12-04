
import json
import uuid

from pathlib import Path

from app.services.participants import load_participants


BASE_DIR = Path(__file__).resolve().parents[2]

WISHLISTS_DIR = BASE_DIR / "data" / "wishlists"
WISHLISTS_FILE = BASE_DIR / "data" / "wishlists.json"

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 Mo


def load_wishlists():
    """Charge les associations entre participants et PDF."""

    if not WISHLISTS_FILE.exists():
        return {}

    with open(WISHLISTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("wishlists", {})


def save_wishlists(wishlists):
    """Enregistre les associations."""

    WISHLISTS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(WISHLISTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            {"wishlists": wishlists},
            file,
            indent=4,
            ensure_ascii=False
        )


def add_wishlist(participant_name, uploaded_file):
    """Ajoute ou remplace le PDF d'un participant."""

    if not uploaded_file or not uploaded_file.filename:
        raise ValueError("Aucun fichier sélectionné.")

    participants = load_participants()

    participant = next(
        (
            p for p in participants
            if p["prenom"].casefold() == participant_name.casefold()
        ),
        None
    )

    if participant is None:
        raise ValueError("Participant introuvable.")

    if not uploaded_file.filename.lower().endswith(".pdf"):
        raise ValueError("Seuls les fichiers PDF sont acceptés.")

    # Lecture limitée à 10 Mo + 1 octet pour détecter les fichiers trop gros
    content = uploaded_file.stream.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Le fichier ne doit pas dépasser 10 Mo.")

    if not content.startswith(b"%PDF-"):
        raise ValueError("Le fichier fourni n'est pas un PDF valide.")

    WISHLISTS_DIR.mkdir(parents=True, exist_ok=True)

    # Nom de fichier généré par l'application
    filename = f"{uuid.uuid4().hex}.pdf"
    filepath = WISHLISTS_DIR / filename

    with open(filepath, "wb") as file:
        file.write(content)

    wishlists = load_wishlists()

    old_wishlist = wishlists.get(participant["prenom"])

    wishlists[participant["prenom"]] = {
        "filename": filename,
        "original_name": Path(uploaded_file.filename).name
    }

    try:
        save_wishlists(wishlists)
    except Exception:
        filepath.unlink(missing_ok=True)
        raise

    # Supprimer l'ancien PDF après remplacement
    if old_wishlist:
        old_file = WISHLISTS_DIR / old_wishlist["filename"]
        old_file.unlink(missing_ok=True)


def get_wishlist(participant_name):
    """Récupère les informations du PDF d'un participant."""

    return load_wishlists().get(participant_name)


def delete_wishlist(participant_name):
    """Supprime le PDF associé à un participant."""

    wishlists = load_wishlists()

    wishlist = wishlists.pop(participant_name, None)

    if wishlist is None:
        return False

    save_wishlists(wishlists)

    filepath = WISHLISTS_DIR / wishlist["filename"]
    filepath.unlink(missing_ok=True)

    return True
