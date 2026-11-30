import random
import json
from pathlib import Path
from app.services.anonymization import anonymize_draw

DRAW_FILE = Path("data/draw.json")

def generate_draw(participants):

    if len(participants) < 2:
        raise ValueError(
            "Il faut au minimum 2 participants."
        )

    recipients = participants.copy()

    while True:
        random.shuffle(recipients)

        if all(
            giver != recipient
            for giver, recipient in zip(participants, recipients)
        ):
            break

    return dict(zip(participants, recipients))


def save_draw(results, correspondence):

    anonymous_results = anonymize_draw(
        results,
        correspondence
    )

    DRAW_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    data = {
        "results": results,
        "correspondence": correspondence,
        "anonymous_results": anonymous_results
    }

    with open(DRAW_FILE, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def load_draw():

    if not DRAW_FILE.exists():
        return None

    with open(DRAW_FILE, "r", encoding="utf-8") as file:
        return json.load(file)