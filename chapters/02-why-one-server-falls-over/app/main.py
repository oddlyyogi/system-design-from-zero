import os

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from codes import decode, encode

DB = os.environ["DATABASE_URL"]
app = FastAPI()


class NewLink(BaseModel):
    url: str


@app.post("/links", status_code=201)
def shorten(link: NewLink):
    with psycopg.connect(DB) as conn:
        row = conn.execute(
            "INSERT INTO links (url) VALUES (%s) RETURNING id", (link.url,)
        ).fetchone()
    return {"code": encode(row[0])}


@app.get("/{code}")
def follow(code: str):
    with psycopg.connect(DB) as conn:
        row = conn.execute(
            "SELECT url FROM links WHERE id = %s", (decode(code),)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(row[0], status_code=302)
