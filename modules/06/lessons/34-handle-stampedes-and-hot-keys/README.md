# 34. Handle Stampedes and Hot Keys

[Course index](../../../../README.md)

## Learning objective

Select appropriate controls for simultaneous misses and highly requested keys.

## Materials

- [stampede_demo.py](resources/01-stampede_demo.py) — Runnable Python standard-library demonstration of simultaneous cold misses and per-key request coalescing.
- [Cache-control selection exercise](resources/02-Cache-control-selection-exercise.txt) — Apply the lesson’s controls to booking-system content without using stale data to allocate inventory.
- [Backstage source record](resources/03-Backstage-source-record.txt) — Production-only factual grounding; not narration or an on-screen resource.

## Check your understanding

A hot key need not become an origin traffic spike.

## Next lesson

Next, plan for losing the cache altogether.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [stampede_demo.py](practice/stampede_demo.py)
