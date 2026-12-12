import os

from fastapi import FastAPI, HTTPException
from psycopg_pool import ConnectionPool
from pydantic import BaseModel

pool = ConnectionPool(os.environ["DATABASE_URL"], max_size=10, open=True)
app = FastAPI()


class Booking(BaseModel):
    seat: int
    user: str


@app.post("/book", status_code=201)
def book(booking: Booking):
    with pool.connection() as conn:
        seat = conn.execute(
            "SELECT id FROM seats WHERE id = %s FOR UPDATE", (booking.seat,)
        ).fetchone()
        if seat is None:
            raise HTTPException(status_code=404, detail="no such seat")
        taken = conn.execute(
            "SELECT 1 FROM bookings WHERE seat_id = %s", (booking.seat,)
        ).fetchone()
        if taken:
            raise HTTPException(status_code=409, detail="seat taken")
        conn.execute(
            "INSERT INTO bookings (seat_id, user_name) VALUES (%s, %s)",
            (booking.seat, booking.user),
        )
    return {"seat": booking.seat, "user": booking.user}
