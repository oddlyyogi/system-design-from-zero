import json
import threading

import pika

QUEUE = "clicks"
DEAD = "clicks.dead"


def declare(channel):
    channel.exchange_declare(DEAD, exchange_type="fanout", durable=True)
    channel.queue_declare(
        DEAD, durable=True, arguments={"x-queue-type": "quorum"}
    )
    channel.queue_bind(DEAD, DEAD)
    channel.queue_declare(
        QUEUE,
        durable=True,
        arguments={
            "x-queue-type": "quorum",
            "x-dead-letter-exchange": DEAD,
        },
    )


class Publisher:
    def __init__(self, url):
        self.params = pika.URLParameters(url)
        self.lock = threading.Lock()
        self.channel = None

    def publish(self, event):
        with self.lock:
            try:
                self.send(event)
            except pika.exceptions.AMQPError:
                self.channel = None  # connection lost: reconnect once
                self.send(event)

    def send(self, event):
        if self.channel is None:
            self.channel = pika.BlockingConnection(self.params).channel()
            declare(self.channel)
        self.channel.basic_publish("", QUEUE, json.dumps(event))
