import os

from app.http_api import serve


if __name__ == "__main__":
    db_path = os.environ.get("FITNESS_DB_PATH", "storage/fitness.sqlite3")
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    serve(db_path, host, port)
