import secrets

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