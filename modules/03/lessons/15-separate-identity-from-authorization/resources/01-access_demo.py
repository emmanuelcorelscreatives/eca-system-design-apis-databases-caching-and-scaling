System Design: APIs, Databases, Caching and Scaling — Lesson 15: Separate Identity from Authorization
Resource: access_demo.py
Purpose: Runnable, self-checking permission-rule demonstration using only Python’s standard library.

Save the following as access_demo.py and run: python3 access_demo.py

BOOKINGS = {
    "b101": {"customer_id": "c1", "venue_id": "v1"},
    "b102": {"customer_id": "c2", "venue_id": "v1"},
    "b201": {"customer_id": "c3", "venue_id": "v2"},
}

JOBS = {
    "j7": {"service_id": "notify-worker", "booking_id": "b101"},
}


def allowed(actor, action, booking_id, job_id=None):
    booking = BOOKINGS.get(booking_id)
    if booking is None:
        return False

    if actor.get("kind") == "customer":
        return (
            action in ("booking.read", "booking.cancel")
            and actor.get("id") == booking["customer_id"]
        )

    if actor.get("kind") == "operator":
        return (
            booking["venue_id"] in actor.get("venues", ())
            and action in actor.get("permissions", ())
        )

    if actor.get("kind") == "service":
        job = JOBS.get(job_id)
        return (
            action == "confirmation.read"
            and action in actor.get("permissions", ())
            and job is not None
            and job["service_id"] == actor.get("id")
            and job["booking_id"] == booking_id
        )

    return False


def check(label, actor, action, booking_id, expected, job_id=None):
    decision = allowed(actor, action, booking_id, job_id)
    assert decision is expected, label
    print(f"{label}: {'ALLOW' if decision else 'DENY'}")


c1 = {"kind": "customer", "id": "c1"}
op1 = {
    "kind": "operator", "id": "op1", "venues": ("v1",),
    "permissions": ("booking.read",),
}
worker = {
    "kind": "service", "id": "notify-worker",
    "permissions": ("confirmation.read",),
}

check("customer own read", c1, "booking.read", "b101", True)
check("customer other read", c1, "booking.read", "b102", False)
check("customer own cancel", c1, "booking.cancel", "b101", True)
check("operator assigned venue", op1, "booking.read", "b102", True)
check("operator other venue", op1, "booking.read", "b201", False)
check("operator cannot cancel", op1, "booking.cancel", "b102", False)
check("service assigned job", worker, "confirmation.read", "b101", True, "j7")
check("service swapped booking", worker, "confirmation.read", "b102", False, "j7")
check("service broader read", worker, "booking.read", "b101", False, "j7")
check("unknown actor kind", {"kind": "unknown"}, "booking.read", "b101", False)
check("missing booking", c1, "booking.read", "b999", False)

Verified course plan date: 2026-10-27