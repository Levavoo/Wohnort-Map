"""Local Windows entry point, also runnable on Linux for integration tests."""

import math
import os
import socket
import threading
import time
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

ROOT = Path(__file__).resolve().parent
WEB = (ROOT / "web").resolve()
full = os.getenv("WOHNORT_DATABASE_URL")
os.environ.update(DATABASE_URL=full or "sqlite:///review.db", API_PREFIX="/api/v1")
if full:
    from app.main import app

    info = {"mode": "PostGIS", "total": 0, "scored": 0}
else:
    import review
    from app.api.routes import health, recommendations
    from app.core.db import engine
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def functions(db, _):
        db.create_function("ln", 1, lambda n: math.log(n) if n and n > 0 else None)

    app = FastAPI()
    # Register the snapshot map before the default PostGIS route.
    for router in [review.router, health.router, recommendations.router]:
        app.include_router(router, prefix="/api/v1")
    info = review.stats()

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.get("/desktop-info")
def desktop_info():
    return info


@app.get("/{path:path}")
def frontend(path: str):
    target = (WEB / path).resolve()
    if not target.is_relative_to(WEB) or path.startswith("api/"):
        raise HTTPException(404)
    if not target.is_file():
        if path.startswith("_nuxt/"):
            raise HTTPException(404)
        target = WEB / "index.html"
    return FileResponse(target)


if __name__ == "__main__":
    with socket.socket() as listener:
        # A stable local origin keeps the browser shortlist across restarts.
        try:
            listener.bind(("127.0.0.1", 48271))
        except OSError:
            listener.bind(("127.0.0.1", 0))
            print("Ersatzport aktiv. Gespeicherte Orte sind an den Browser und Port gebunden.")
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/finder"
        server = uvicorn.Server(
            uvicorn.Config(app, log_level="warning", access_log=False)
        )

        def open_browser():
            while not server.started:
                time.sleep(0.1)
            print(
                "Wohnort-Map:", url, "\nZum Beenden hier Strg+C druecken.", flush=True
            )
            if os.name == "nt":
                try:
                    os.startfile(url)
                except OSError:
                    print("Bitte die Adresse oben im Browser oeffnen.")

        threading.Thread(target=open_browser, daemon=True).start()
        server.run(sockets=[listener])
        if not server.started:
            raise SystemExit(1)
