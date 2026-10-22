import os


def get_ice_servers() -> list[dict]:
    servers: list[dict] = [
        {"urls": "stun:stun.l.google.com:19302"},
        {"urls": "stun:stun1.l.google.com:19302"},
    ]
    turn_url = os.getenv("VIDEO_TURN_URL")
    turn_user = os.getenv("VIDEO_TURN_USERNAME")
    turn_cred = os.getenv("VIDEO_TURN_CREDENTIAL")
    if turn_url and turn_user and turn_cred:
        servers.append({
            "urls": turn_url,
            "username": turn_user,
            "credential": turn_cred,
        })
    return servers
