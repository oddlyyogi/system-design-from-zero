import json
import os

import pika
import psycopg

from events import QUEUE, declare

BATCH = 100
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)


def parse(body):
    event = json.loads(body)
    return {
        "event_id": event["event_id"],
        "link_id": int(event["link_id"]),
        "clicked_at": event["clicked_at"],
    }


def save(events):
    with db.cursor() as cur:
        cur.executemany(
            """INSERT INTO clicks (event_id, link_id, clicked_at)
               VALUES (%(event_id)s, %(link_id)s, %(clicked_at)s)
               ON CONFLICT (link_id, event_id) DO NOTHING""",
            events,
        )
        return cur.rowcount


def main():
    params = pika.URLParameters(os.environ["RABBIT_URL"])
    channel = pika.BlockingConnection(params).channel()
    declare(channel)
    channel.basic_qos(prefetch_count=BATCH)
    batch, tags = [], []
    for method, _, body in channel.consume(QUEUE, inactivity_timeout=0.5):
        if method is not None:
            try:
                batch.append(parse(body))
                tags.append(method.delivery_tag)
            except (ValueError, KeyError):
                print("bad message, rejecting:", body[:40], flush=True)
                channel.basic_reject(method.delivery_tag, requeue=True)
        if batch and (method is None or len(batch) == BATCH):
            saved = save(batch)
            channel.basic_ack(tags[-1], multiple=True)
            print(f"saved {saved} of {len(batch)} clicks", flush=True)
            batch, tags = [], []


main()
