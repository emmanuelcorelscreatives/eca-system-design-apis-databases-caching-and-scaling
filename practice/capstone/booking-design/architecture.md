# Architecture — capstone-example-v1

Choose a modular monolith at launch. Booking System contains Booking API, with
Request Handler, Catalog Module, Booking Module, Payment Adapter and Outbox
Publisher; Booking DB is authoritative. Event Queue connects publisher to
Notification Worker. Payment Provider and Email Provider are external.

Catalog Module owns listing records. Booking Module owns claims, holds, bookings,
payment attempts and booking-event outbox. Worker owns delivery receipts, never
booking writes. L72's generic “Booking Service” means this same Booking Module
responsibility, not an additional writer.

Original Mermaid text, retained without source edits:
- [Context](diagrams/context.mmd)
- [Components](diagrams/components.mmd)
- [Deployment](diagrams/deployment.mmd)
- [Successful booking](diagrams/successful-booking.mmd)
- [Competing customers](diagrams/competing-customers.mmd)
- [Payment uncertainty](diagrams/payment-uncertainty.mmd)
- [Event recovery](diagrams/event-recovery.mmd)

Deployment: Edge Router fronts two instances of one Booking API, Zone A and B.
Single Booking DB primary in A; worker in B; queue has a separate managed-service
failure domain. Two API instances do not make the writer zone-failure tolerant.
No actual deploy, diagram rendering or exported image is claimed.

Success sequence depicts confirmed response *after* accepted payment and atomic
confirmation/outbox commit. Our [API](api.md) exposes the asynchronous L69 path:
202 first, later verified reconciliation. These are contextual outcomes, not a
contradiction to hide by renaming pending as confirmed. Callback verification
and authoritative ownership/deadline checks are mandatory before transition.

## L70 cache overlay (authored here, not a source diagram)

For the failure-review variant, search flows from Request Handler to Catalog
Module to a Redis display cache; misses or loss pass a shared origin-admission
budget before Booking DB reads. That admission decision must not depend on the
failed cache. The allocation path remains Request Handler → Booking Module →
Booking DB, with its own budget; no claim or confirmation enters Redis. Placement
and failure-domain of the cache and admission mechanism are open implementation
choices. L68 diagrams intentionally omit this overlay rather than relocating the
cache into an invented source zone or changing the original seven definitions.
