System Design: APIs, Databases, Caching and Scaling — Lesson 45: Delivery Semantics and Idempotent Consumers
Resource: demo.py
Purpose: Run a RabbitMQ redelivery and durable consumer-deduplication exercise.

import json
import sqlite3
import sys

import pika

QUEUE = "booking_confirmed_l45"
DATABASE = "booking_demo.sqlite3"
EVENT = {
    "version": 1,
    "event_id": "evt-1042-confirmed",
    "booking_id": "bk-1042",
    "type": "BookingConfirmed",
}


def inspect():
    connection = sqlite3.connect(DATABASE)
    try:
        rows = connection.execute(
            "SELECT booking_id, purpose, event_id "
            "FROM notification_jobs ORDER BY booking_id, purpose"
        ).fetchall()
        print("notification_jobs:", rows)
    finally:
        connection.close()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {
        "publish", "interrupt", "consume", "inspect"
    }:
        raise SystemExit("Usage: python demo.py publish|interrupt|consume|inspect")

    mode = sys.argv[1]
    if mode == "inspect":
        inspect()
        return

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="localhost")
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE, durable=True)

    if mode == "publish":
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE,
            body=json.dumps(EVENT).encode("utf-8"),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        print("Published:", EVENT["event_id"])
        connection.close()
        return

    method, properties, body = channel.basic_get(queue=QUEUE, auto_ack=False)
    if method is None:
        print("No message waiting")
        connection.close()
        return

    event = json.loads(body)
    print("Received:", event["event_id"], "redelivered:", method.redelivered)

    database = sqlite3.connect(DATABASE)
    try:
        database.execute(
            "CREATE TABLE IF NOT EXISTS notification_jobs ("
            "booking_id TEXT NOT NULL, "
            "purpose TEXT NOT NULL, "
            "event_id TEXT NOT NULL, "
            "PRIMARY KEY (booking_id, purpose))"
        )
        database.commit()
        with database:
            cursor = database.execute(
                "INSERT INTO notification_jobs (booking_id, purpose, event_id) "
                "VALUES (?, ?, ?) "
                "ON CONFLICT(booking_id, purpose) DO NOTHING",
                (event["booking_id"], "confirmation", event["event_id"]),
            )
            created = cursor.rowcount == 1
    finally:
        database.close()

    print("Notification job:", "created" if created else "already present")
    if mode == "interrupt":
        print("Closing connection before acknowledgement")
        connection.close()
        return

    channel.basic_ack(delivery_tag=method.delivery_tag)
    print("Acknowledgement sent")
    connection.close()


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-27