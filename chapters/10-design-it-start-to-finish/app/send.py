import json
import os
import sys
import uuid

import pika

from events import QUEUE, declare

params = pika.URLParameters(os.environ["RABBIT_URL"])
channel = pika.BlockingConnection(params).channel()
declare(channel)

if sys.argv[1] == "poison":
    channel.basic_publish("", QUEUE, "this is not json")
    print("sent 1 poison message")

if sys.argv[1] == "duplicate":
    event = {
        "event_id": str(uuid.uuid4()),
        "link_id": 42,
        "clicked_at": "2026-12-10T12:00:00+00:00",
    }
    for _ in range(2):
        channel.basic_publish("", QUEUE, json.dumps(event))
    print("sent the same event twice:", event["event_id"])
