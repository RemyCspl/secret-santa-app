import random


def generate_anonymous_numbers(participants):

    numbers = list(range(1, len(participants) + 1))

    random.shuffle(numbers)

    return dict(zip(participants, numbers))

def anonymize_draw(draw_results, correspondence):

    anonymous_results = {}

    for giver, recipient in draw_results.items():

        anonymous_giver = correspondence[giver]
        anonymous_recipient = correspondence[recipient]

        anonymous_results[anonymous_giver] = anonymous_recipient

    return anonymous_results
