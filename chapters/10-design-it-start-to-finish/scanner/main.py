import asyncio
import os
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
rng = random.Random(42)
DELAY = float(os.environ.get("SCAN_DELAY", "0"))
FAIL_RATE = float(os.environ.get("SCAN_FAIL_RATE", "0"))


class Check(BaseModel):
    url: str


@app.post("/check")
async def check(item: Check):
    await asyncio.sleep(DELAY)
    if rng.random() < FAIL_RATE:
        raise HTTPException(status_code=503, detail="scanner overloaded")
    return {"safe": "malware" not in item.url}
