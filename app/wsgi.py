"""WSGI entry point for Gunicorn."""
from app import app, init_db

init_db()

if __name__ == "__main__":
    app.run()
