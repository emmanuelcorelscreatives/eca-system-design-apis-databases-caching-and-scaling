# 15. Separate Identity from Authorization

[Course index](../../../../README.md)

## Learning objective

Create resource-level permission rules for customers, operators and services.

## Materials

- [access_demo.py](resources/01-access_demo.py) — Runnable, self-checking permission-rule demonstration using only Python’s standard library.
- [Booking permission worksheet](resources/02-Booking-permission-worksheet.txt) — Extend the demonstrated rules to each protected booking operation and its denial tests.
- [Authorization source notes](resources/03-Authorization-source-notes.txt) — Primary-source grounding for the permission rules and denial tests.

## Check your understanding

Knowing a caller is not the same as granting access.

## Next lesson

Next, make repeated booking requests safe.

- [Extracted access_demo.py](practice/access_demo.py) — source-only copy; read the original resource for setup and checks.

### Check your local result

Run `python access_demo.py`. The program checks 11 authorization decisions against synthetic booking fixtures. Expect the owner read to be allowed and the other-customer read to be denied. An operator can read an assigned venue but cannot cancel with read-only permissions. An assigned notification worker can read the confirmation only for the matching job and booking. A missing booking or unknown actor is denied. These checks cover the exercise function, not a deployed service or its authentication layer.
