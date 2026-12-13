System Design: APIs, Databases, Caching and Scaling — Lesson 24: Workshop: Defend the Data Model
Resource: booking-model.md
Purpose: A worked ER diagram, field dictionary, endpoint-to-query/index matrix, and repeatable workshop template.

# Booking data model

Primary authoritative store: PostgreSQL. This is a proposed model, not a claim that its candidate indexes have been benchmarked.

## Entity-relationship diagram

Paste the contents of this fenced block into the Code panel at mermaid.live.

```mermaid
erDiagram
    OPERATORS ||..o{ LISTINGS : manages
    LISTINGS ||..o{ SLOTS : offers
    CUSTOMERS ||..o{ HOLDS : creates
    SLOTS ||..o{ HOLDS : has_history
    HOLDS ||..o| BOOKINGS : produces

    OPERATORS {
        bigint id PK
        text name
    }
    CUSTOMERS {
        bigint id PK
        text name
    }
    LISTINGS {
        bigint id PK
        bigint operator_id FK
        text title
        text city
        text time_zone
    }
    SLOTS {
        bigint id PK
        bigint listing_id FK
        timestamptz starts_at
        timestamptz ends_at
        bigint price_minor
        char(3) currency_code
    }
    HOLDS {
        bigint id PK
        bigint slot_id FK
        bigint customer_id FK
        text status
        timestamptz expires_at
        timestamptz created_at
    }
    BOOKINGS {
        bigint id PK
        bigint hold_id FK, UK
        text status
        bigint amount_minor
        char(3) currency_code
        timestamptz created_at
    }
```

Each booking reaches its customer through its hold. The slot-to-hold relationship includes historical holds; the diagram does not state an allocation rule for simultaneous requests.

## Table dictionary

All fields below are required unless stated otherwise. IDs are proposed `bigint` primary keys. Referenced IDs are proposed foreign keys. Preserve referenced rows as required by the booking record-retention policy rather than assuming a cascading delete.

| Table.field | Type | Meaning and proposed rule |
|---|---|---|
| operators.id | bigint | Primary key for one operator. |
| operators.name | text | Operator display name; required. |
| customers.id | bigint | Primary key for one customer. |
| customers.name | text | Customer display name; required. |
| listings.id | bigint | Primary key for one listing. |
| listings.operator_id | bigint | Required foreign key to operators.id. |
| listings.title | text | Customer-facing listing title. |
| listings.city | text | City used by the example listing filter. |
| listings.time_zone | text | Named time zone used to display slot instants as local appointment times; validate against the application's supported zone names. |
| slots.id | bigint | Primary key for one fixed appointment slot. |
| slots.listing_id | bigint | Required foreign key to listings.id. |
| slots.starts_at | timestamptz | Start instant; must precede ends_at. |
| slots.ends_at | timestamptz | End instant. |
| slots.price_minor | bigint | Listed nonnegative price in minor currency units; validate the supported currency's unit convention. |
| slots.currency_code | char(3) | Currency code for price_minor; validate against supported currencies. |
| holds.id | bigint | Primary key for one hold record. |
| holds.slot_id | bigint | Required foreign key to slots.id; historical rows may share a slot_id. |
| holds.customer_id | bigint | Required foreign key to customers.id. |
| holds.status | text | Recorded hold state, such as held, expired, or cancelled; booking-domain writes own changes. |
| holds.expires_at | timestamptz | Instant after which a hold is no longer treated as unexpired. |
| holds.created_at | timestamptz | Creation instant; also orders the example customer-history endpoint. |
| bookings.id | bigint | Primary key for one booking. |
| bookings.hold_id | bigint | Required foreign key to holds.id; unique so one hold leads to at most one booking row. |
| bookings.status | text | Recorded booking state, such as pending, confirmed, or cancelled; booking-domain writes own changes. |
| bookings.amount_minor | bigint | Nonnegative agreed amount in minor currency units, captured for this booking. |
| bookings.currency_code | char(3) | Currency code captured with amount_minor. |
| bookings.created_at | timestamptz | Booking creation instant. |

The application should obtain booking amount_minor and currency_code from the agreed price rather than reinterpret a later slot price. The dictionary describes fields and proposed record constraints; a complete inventory-allocation rule is a separate design decision.

## Endpoint-to-query/index matrix

These are candidate B-tree access paths. A primary key or unique constraint already supplies its own supporting index in PostgreSQL; do not duplicate it. Confirm choices against representative data and query plans.

| Endpoint and contract detail | Tables and likely query shape | Candidate access path |
|---|---|---|
| GET /listings?city=...; order by listings.id ascending | Filter listings.city; order by listings.id. | listings(city, id) |
| GET /listings/{listingId}/slots?from=...&to=...; order by slots.starts_at, slots.id ascending | Filter slots.listing_id and a half-open starts_at range; order by starts_at, id. For displayed availability, fetch holds for the returned slot IDs in one grouped lookup. | slots(listing_id, starts_at, id); holds(slot_id) for the grouped lookup |
| GET /slots/{slotId} | Find slots.id. | slots primary key |
| POST /holds | Find requested slots.id and customers.id; insert holds with their IDs. | slots and customers primary keys; index choice does not establish allocation correctness |
| POST /bookings | Find holds.id; insert bookings with a unique hold_id. | holds primary key; bookings unique hold_id |
| GET /bookings/{bookingId} | Find bookings.id; join holds on bookings.hold_id to identify customer and slot when needed. | bookings and holds primary keys |
| POST /bookings/{bookingId}/cancellations | Find bookings.id for the requested booking; update its recorded status under the endpoint's permission rules. | bookings primary key |
| GET /customers/{customerId}/bookings; order by holds.created_at, holds.id descending | Filter holds.customer_id; order holds; join bookings on bookings.hold_id. Specify whether the endpoint returns only holds that have a booking row. | holds(customer_id, created_at DESC, id DESC); bookings unique hold_id |

## Store-choice paragraph

PostgreSQL is the proposed authoritative store for operators, customers, listings, slots, holds, and bookings. Foreign keys and a unique booking-to-hold reference express important record relationships. A document representation may be convenient for listing content, but these example requests also traverse several related records. A key-value representation can retrieve a known key, but the joins and relationship checks in this design would need additional application design. Neither alternative is required as a second authoritative store.

## Your approximately 60-minute workshop

- 15 minutes: Draw your own entities, keys, and one/optional/many relationships.
- 15 minutes: Complete types, required fields, field meanings, money representation, time zones, and referenced keys.
- 20 minutes: Map core endpoints to tables, filters, sort order, joins, and candidate indexes.
- 10 minutes: Trace a booking to its customer, slot, listing, and operator; match every endpoint filter and sort to a dictionary field; identify unsupported indexes and unresolved decisions.

Hand in one diagram, one field-level dictionary, one endpoint-to-query/index matrix, and a short primary-store rationale. State open decisions explicitly; do not present an untested index as a measured performance result.

Verified course plan date: 2026-10-27