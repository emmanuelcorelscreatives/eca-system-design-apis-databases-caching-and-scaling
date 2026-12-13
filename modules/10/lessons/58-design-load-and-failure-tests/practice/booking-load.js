import http from 'k6/http';
import { check } from 'k6';
import exec from 'k6/execution';

// Supply IDs from the isolated staging fixture, not made-up IDs.
const listings = JSON.parse(open('./listing-ids.json'));
const slots = JSON.parse(open('./slot-ids.json'));
const base = (__ENV.BASE_URL || '').replace(/\/$/, '');
const token = __ENV.TOKEN;

// This teaching copy only permits an explicitly enabled loopback target.
if (__ENV.ALLOW_LOCAL_LAB !== '1' ||
    !/^http:\/\/127\.0\.0\.1:[1-9][0-9]{0,4}(?:\/v1)?$/.test(base)) {
  throw new Error('Only an explicitly enabled 127.0.0.1 HTTP lab is supported');
}
const validIds = (ids, minimum) => Array.isArray(ids) && ids.length >= minimum &&
  ids.every(id => typeof id === 'string' && id.trim() !== '') && new Set(ids).size === ids.length;
if (!token || !validIds(listings, 100) || !validIds(slots, 5000)) {
  throw new Error('Set a synthetic lab token and provide distinct nonempty fixture IDs');
}

const phases = (baseline, peak) => [
  { target: baseline, duration: '1m' },
  { target: peak, duration: '1m' },
  { target: peak, duration: '2m' },
  { target: baseline, duration: '1m' },
];

function stream(baseline, peak, fn) {
  return {
    executor: 'ramping-arrival-rate',
    exec: fn,
    startRate: baseline,
    timeUnit: '1s',
    preAllocatedVUs: 100,
    maxVUs: 500,
    stages: phases(baseline, peak),
  };
}

export const options = {
  scenarios: {
    listings: stream(60, 120, 'readListing'),
    slots: stream(30, 60, 'readSlots'),
    holds: stream(8, 16, 'createHold'),
  },
  thresholds: {
    'http_req_duration{scenario:listings}': ['p(95)<400', 'p(99)<900'],
    'http_req_duration{scenario:slots}': ['p(95)<500', 'p(99)<1000'],
    'http_req_duration{scenario:holds}': ['p(99)<1200'],
    'checks{scenario:listings}': ['rate==1'],
    'checks{scenario:slots}': ['rate==1'],
    'checks{scenario:holds}': ['rate==1'],
    dropped_iterations: ['count==0'],
  },
};

const headers = {
  Authorization: `Bearer ${token}`,
  'Content-Type': 'application/json',
};
const params = { headers, timeout: '5s', redirects: 0 };

export function readListing() {
  const id = listings[exec.scenario.iterationInTest % listings.length];
  const response = http.get(`${base}/listings/${encodeURIComponent(id)}`, params);
  check(response, { 'listing read succeeded': (r) => r.status === 200 });
}

export function readSlots() {
  const id = listings[exec.scenario.iterationInTest % listings.length];
  const response = http.get(`${base}/listings/${encodeURIComponent(id)}/slots`, params);
  check(response, { 'slot read succeeded': (r) => r.status === 200 });
}

export function createHold() {
  const index = exec.scenario.iterationInTest;
  if (index >= slots.length) throw new Error('Slot fixture exhausted');

  const held = http.post(
    `${base}/holds`,
    JSON.stringify({ slot_id: slots[index] }),
    params
  );
  check(held, { 'hold created': (r) => r.status === 201 });
  if (held.status !== 201 || index % 4 !== 0) return;

  const holdId = held.json('id');
  if (!holdId) throw new Error('Hold response has no id');
  const booked = http.post(
    `${base}/bookings`,
    JSON.stringify({ hold_id: holdId }),
    params
  );
  check(booked, { 'booking confirmed': (r) => r.status === 201 });
}

// Run only against your isolated deployment after aligning paths, fields,
// statuses, authorization, payment behavior, and fixtures with its contract.
// No service setup or live-run command is provided in this offline batch.
// This file covers ordinary traffic. Execute contention and injected faults
// as separate, controlled cases from booking-test-plan.md.
