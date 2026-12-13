System Design: APIs, Databases, Caching and Scaling — Lesson 39: Design Stateless Application Instances
Resource: init.sql
Purpose: Creates one authoritative, pre-existing example booking in PostgreSQL.

CREATE TABLE IF NOT EXISTS bookings (
    booking_id text PRIMARY KEY,
    customer_id text NOT NULL,
    status text NOT NULL
);
INSERT INTO bookings (booking_id, customer_id, status)
VALUES ('BK-204', 'customer-17', 'confirmed')
ON CONFLICT (booking_id) DO NOTHING;


Verified course plan date: 2026-10-27