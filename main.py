import os

from app.run import create_app, socketio

app = create_app()

if __name__ == "__main__":
    socketio.run(
        app,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8080)),
        debug=app.config.get("DEBUG", False),
        allow_unsafe_werkzeug=True,
    )
