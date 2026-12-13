System Design: APIs, Databases, Caching and Scaling — Lesson 14: Design Requests and Responses
Resource: booking-contract.md
Purpose: A reusable sample request-and-response contract with linked identifiers and explicit validation, status, pagination, error, and version rules.

# Booking API sample contract

Designed examples, not responses from a running service.

Base path: /v1. Request bodies use application/json. Successful responses with bodies use {"data": ...}; collections also include "page". Failed requests use {"error":{"code":string,"message":string,"field":string|null}}. All timestamps in these examples use UTC with a Z suffix. Reject unknown request-body fields. Required string identifiers must be nonempty.

GET /v1/listings?limit=2
No request body.
HTTP/1.1 200 OK
Content-Type: application/json
{"data":[{"id":"lst_17","name":"Harbor Studio"},{"id":"lst_18","name":"Garden Studio"}],"page":{"nextCursor":"tkn_7qP"}}

GET /v1/listings?limit=2&cursor=tkn_7qP
HTTP/1.1 200 OK
Content-Type: application/json
{"data":[{"id":"lst_19","name":"Loft Studio"}],"page":{"nextCursor":null}}

Collection rule: limit defaults to 20 and must be an integer from 1 through 50. Listings are ordered by id ascending. nextCursor is an opaque token: pass it back unchanged, retaining the same collection path and limit. null means there is no next page. Invalid limit or cursor input returns 400.

GET /v1/listings/lst_17/slots?limit=2
HTTP/1.1 200 OK
Content-Type: application/json
{"data":[{"id":"slot_42","listingId":"lst_17","startsAt":"2030-06-01T11:00:00Z","availability":"available"}],"page":{"nextCursor":null}}
The slots collection uses the same limit and page rules. Displayed availability does not guarantee a later hold request will succeed.

POST /v1/holds
Content-Type: application/json
{"slotId":"slot_42"}
HTTP/1.1 201 Created
Location: /v1/holds/hold_93
Content-Type: application/json
{"data":{"id":"hold_93","slotId":"slot_42","status":"held","expiresAt":"2030-06-01T10:05:00Z"}}
Required body: slotId, a nonempty string. No additional body fields.

POST /v1/bookings
Content-Type: application/json
{"holdId":"hold_93"}
HTTP/1.1 201 Created
Location: /v1/bookings/bkg_61
Content-Type: application/json
{"data":{"id":"bkg_61","holdId":"hold_93","status":"confirmed"}}
Required body: holdId, a nonempty string. This is one successful response example.

POST /v1/bookings/bkg_61/cancellations
Content-Type: application/json
{"reason":"change_of_plans"}
HTTP/1.1 201 Created
Location: /v1/bookings/bkg_61/cancellations/can_14
Content-Type: application/json
{"data":{"id":"can_14","bookingId":"bkg_61","status":"recorded"}}
Required body: reason, with the allowed value change_of_plans in this sample contract. No additional body fields.

Invalid shape example:
POST /v1/holds
Content-Type: application/json
{"slotId":17}
HTTP/1.1 400 Bad Request
Content-Type: application/json
{"error":{"code":"INVALID_REQUEST","message":"slotId must be a nonempty string","field":"slotId"}}
Missing required fields, wrong types, disallowed values, unknown fields, and malformed JSON also return 400 with INVALID_REQUEST and a message identifying the problem. For malformed JSON, field is null.

Unavailable slot example:
POST /v1/holds
Content-Type: application/json
{"slotId":"slot_42"}
HTTP/1.1 409 Conflict
Content-Type: application/json
{"error":{"code":"SLOT_UNAVAILABLE","message":"Slot cannot be held","field":"slotId"}}

Unknown listing example:
GET /v1/listings/lst_missing
HTTP/1.1 404 Not Found
Content-Type: application/json
{"error":{"code":"NOT_FOUND","message":"Listing not found","field":null}}

Version rule: all supported examples and generated Location paths use /v1. Unsupported paths, including /v2/listings while /v2 is not supported, return 404 with the same error shape; they do not silently switch versions. Publish a separately documented version for a breaking field change.

Verified course plan date: 2026-10-27