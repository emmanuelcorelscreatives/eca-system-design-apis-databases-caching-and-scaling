System Design: APIs, Databases, Caching and Scaling — Lesson 34: Handle Stampedes and Hot Keys
Resource: stampede_demo.py
Purpose: Runnable Python standard-library demonstration of simultaneous cold misses and per-key request coalescing.

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event, Lock
from time import sleep

CLIENTS = 12
KEY = "listing:42:details"


def run(mode):
    gate = Barrier(CLIENTS)
    miss_gate = Barrier(CLIENTS)
    lock = Lock()
    cached = {}
    in_flight = {}
    reads = 0

    def origin(key):
        nonlocal reads
        with lock:
            reads += 1
        sleep(0.2)
        return {"name": "Harbor tour", "key": key}

    def coalesced(key):
        with lock:
            if key in cached:
                return cached[key]
            flight = in_flight.get(key)
            leader = flight is None
            if leader:
                flight = {"ready": Event()}
                in_flight[key] = flight

        if leader:
            try:
                value = origin(key)
            except Exception as error:
                with lock:
                    flight["error"] = error
                    in_flight.pop(key, None)
                    flight["ready"].set()
                raise
            with lock:
                cached[key] = value
                flight["value"] = value
                in_flight.pop(key, None)
                flight["ready"].set()
            return value

        flight["ready"].wait()
        if "error" in flight:
            raise flight["error"]
        return flight["value"]

    def request(_):
        gate.wait()
        if mode == "uncoordinated":
            if KEY in cached:
                return cached[KEY]
            # Force every request to observe this cold miss.
            miss_gate.wait()
            value = origin(KEY)
            cached[KEY] = value
            return value
        return coalesced(KEY)

    with ThreadPoolExecutor(max_workers=CLIENTS) as pool:
        values = list(pool.map(request, range(CLIENTS)))

    assert all(value == values[0] for value in values)
    print(f"{mode}: origin fetches = {reads}")
    if mode == "coalesced":
        coalesced(KEY)
        print(f"follow-up cache hit: origin fetches = {reads}")


run("uncoordinated")
run("coalesced")


Verified course plan date: 2026-10-27