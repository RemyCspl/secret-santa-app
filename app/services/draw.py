import random
import json
from pathlib import Path
from app.services.anonymization import anonymize_draw

DRAW_FILE = Path("data/draw.json")


def generate_draw(participants, restrictions=None):
    """
    Génère un tirage Secret Santa en respectant
    les restrictions définies.
    """

    if len(participants) < 2:
        raise ValueError(
            "Il faut au moins deux participants pour effectuer un tirage."
        )

    if len(set(participants)) != len(participants):
        raise ValueError(
            "La liste contient des participants en double."
        )

    restrictions = restrictions or {}

    # Associer chaque donneur à son destinataire
    results = {}

    # Liste des destinataires déjà attribués
    assigned = set()

    def assign():
        # Tous les participants ont un destinataire
        if len(results) == len(participants):
            return True

        # Identifier les donneurs qui n'ont pas encore été traités
        remaining = [
            participant
            for participant in participants
            if participant not in results
        ]

        # Choisir celui qui a le moins de destinataires possibles
        giver = None
        candidates = None

        for participant in remaining:

            possible = [
                candidate
                for candidate in participants
                if candidate != participant
                and candidate not in assigned
                and candidate not in restrictions.get(participant, [])
            ]

            if candidates is None or len(possible) < len(candidates):
                giver = participant
                candidates = possible

        # Aucune attribution possible : retour en arrière
        if not candidates:
            return False

        # Mélanger les possibilités pour conserver l'aléatoire
        random.shuffle(candidates)

        for recipient in candidates:

            results[giver] = recipient
            assigned.add(recipient)

            if assign():
                return True

            # Annuler l'attribution et essayer une autre possibilité
            del results[giver]
            assigned.remove(recipient)

        return False

    if not assign():
        raise ValueError(
            "Impossible de générer un tirage avec les restrictions actuelles. "
            "Essaie de supprimer certaines restrictions."
        )

    return results



def save_draw(results, correspondence, access_tokens):
    anonymous_results = anonymize_draw(results, correspondence)

    DRAW_FILE.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "results": results,
        "correspondence": correspondence,
        "anonymous_results": anonymous_results,
        "access_tokens": access_tokens
    }

    with open(DRAW_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_draw():

    if not DRAW_FILE.exists():
        return None

    with open(DRAW_FILE, "r", encoding="utf-8") as file:
        return json.load(file)