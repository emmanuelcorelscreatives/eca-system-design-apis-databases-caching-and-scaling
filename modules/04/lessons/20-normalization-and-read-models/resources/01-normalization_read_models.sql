System Design: APIs, Databases, Caching and Scaling — Lesson 20: Normalization and Read Models
Resource: normalization_read_models.sql
Purpose: Reproduce the source records and both read projections in a writable PostgreSQL practice database. Paste the statements in order into one psql session; the tables are temporary to that session.

SET TIME ZONE 'UTC';

CREATE TEMP TABLE listings (
    listing_id integer PRIMARY KEY,
    title text NOT NULL,
    city text NOT NULL
);

CREATE TEMP TABLE slots (
    slot_id integer PRIMARY KEY,
    listing_id integer NOT NULL REFERENCES listings(listing_id),
    starts_at timestamptz NOT NULL
);

CREATE TEMP TABLE customers (
    customer_id integer PRIMARY KEY
);

CREATE TEMP TABLE bookings (
    booking_id integer PRIMARY KEY,
    slot_id integer NOT NULL REFERENCES slots(slot_id),
    customer_id integer NOT NULL REFERENCES customers(customer_id),
    status text NOT NULL
);

INSERT INTO listings (listing_id, title, city) VALUES
    (10, 'Harbor Kayaks', 'Boston'),
    (20, 'Hill Studio', 'Denver');

INSERT INTO slots (slot_id, listing_id, starts_at) VALUES
    (101, 10, '2026-11-05 15:00:00+00'),
    (102, 10, '2026-11-06 15:00:00+00'),
    (201, 20, '2026-11-07 15:00:00+00');

INSERT INTO customers (customer_id) VALUES (7), (8);

INSERT INTO bookings (booking_id, slot_id, customer_id, status) VALUES
    (9001, 101, 7, 'confirmed'),
    (9002, 201, 8, 'cancelled');

SELECT listing_id, title, city
FROM listings
ORDER BY listing_id;

SELECT booking_id, slot_id, customer_id, status
FROM bookings
ORDER BY booking_id;

CREATE TEMP TABLE listing_search AS
SELECT
    l.listing_id,
    l.title,
    l.city,
    COUNT(s.slot_id)::integer AS scheduled_slot_count,
    MIN(s.starts_at) AS first_scheduled_start
FROM listings AS l
LEFT JOIN slots AS s ON s.listing_id = l.listing_id
GROUP BY l.listing_id, l.title, l.city;

SELECT listing_id, title, city, scheduled_slot_count, first_scheduled_start
FROM listing_search
ORDER BY listing_id;

CREATE TEMP TABLE city_booking_report AS
SELECT
    l.city,
    b.status,
    COUNT(*)::integer AS booking_count
FROM bookings AS b
JOIN slots AS s ON s.slot_id = b.slot_id
JOIN listings AS l ON l.listing_id = s.listing_id
GROUP BY l.city, b.status;

SELECT city, status, booking_count
FROM city_booking_report
ORDER BY city, status;

Verified course plan date: 2026-10-27