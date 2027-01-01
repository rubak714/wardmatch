"""The web server: takes order lines, works through them in the background, keeps the decisions."""

import csv
import io
import logging
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .desk import Desk
from .store import Store

STATIC = Path(__file__).parent / "static"
MAX_LINES = 500
log = logging.getLogger("wardmatch")


class NewLines(BaseModel):
    text: str = Field(max_length=100_000)


class Decision(BaseModel):
    article: str | None = None  # None: reject the line
    packs: int | None = Field(None, ge=1, le=10_000)


def work(desk, store, wake, stop):
    """One line after the other: a language model on a normal computer has no time for two."""
    while not stop.is_set():
        line = store.next_waiting()
        if line is None:
            wake.wait()
            wake.clear()
            continue
        try:
            result = desk.solve(line["text"])
        except Exception:  # one bad line must not stop the others
            log.exception("line %s failed", line["id"])
            result = {"outcome": "ask", "message": "Something went wrong. Please check by hand.",
                      "read_by": "rules", "category": None, "quantity": None,
                      "details": [], "unused": [], "unsaid": [], "unusual": False,
                      "offers": [], "closest": []}  # fmt: skip
        # The agent was wrong more often in the exam, so a person has to check its reading.
        # A surprisingly big order also waits for a second look.
        ready = (
            result["outcome"] == "match" and result["read_by"] == "rules" and not result["unusual"]
        )
        store.propose(line["id"], ready, result)


def safe_cell(value):
    """A spreadsheet runs a cell that starts with one of these signs as a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def create_app(desk=None, store=None):
    desk = desk or Desk()
    store = store or Store()
    wake, stop = threading.Event(), threading.Event()
    known = {a.id: a for a in desk.articles}

    @asynccontextmanager
    async def lifespan(app):
        worker = threading.Thread(target=work, args=(desk, store, wake, stop), daemon=True)
        worker.start()
        yield
        stop.set()
        wake.set()

    app = FastAPI(title="WardMatch", lifespan=lifespan)

    @app.get("/api/status")
    def status():
        return {
            "agent": desk.agent is not None,
            "missing_models": desk.missing,
            "articles": len(desk.articles),
            "cleaning": desk.cleaning,
        }

    @app.get("/api/lines")
    def lines():
        return store.all()

    @app.post("/api/lines", status_code=201)
    def add(new: NewLines):
        texts = [t.strip()[:300] for t in new.text.splitlines() if t.strip()]
        if not texts:
            raise HTTPException(422, "There is no line in this text.")
        if len(texts) > MAX_LINES:
            raise HTTPException(422, f"Please send at most {MAX_LINES} lines at once.")
        store.add(texts)
        wake.set()
        return {"added": len(texts)}

    @app.post("/api/lines/{line_id}/decision", status_code=204)
    def decide(line_id: int, decision: Decision):
        if decision.article is not None and decision.article not in known:
            raise HTTPException(422, "This article is not in the catalogue.")
        store.decide(line_id, decision.article, decision.packs)

    @app.delete("/api/lines", status_code=204)
    def clear():
        store.clear()

    @app.get("/api/order.csv")
    def order():
        """What a person has approved, ready for the ordering system."""
        out = io.StringIO()
        w = csv.writer(out, delimiter=";")
        w.writerow(["line", "supplier", "article", "description", "packs", "price per pack"])
        for line in store.all():
            if line["state"] == "approved":
                a = known[line["article"]]
                row = [line["text"], a.supplier, a.sku, a.text, line["packs"], a.price]
                w.writerow(map(safe_cell, row))
        headers = {"Content-Disposition": "attachment; filename=order.csv"}
        return Response("\ufeff" + out.getvalue(), media_type="text/csv", headers=headers)

    if STATIC.exists():
        app.mount("/", StaticFiles(directory=STATIC, html=True))
    return app
