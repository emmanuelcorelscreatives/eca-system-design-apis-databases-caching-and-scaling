// Run with Node, not k6. The offline VM has mock imports and no network.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const manifest = JSON.parse(readFileSync(new URL('./extraction-manifest.json', import.meta.url)));
const asset = manifest.entries.find(item => item.lesson === 58).asset;
const script = readFileSync(new URL('../../' + asset, import.meta.url), 'utf8');
const ids = (prefix, count) => Array.from({ length: count }, (_, i) => `${prefix}-${i}`);
const env = { BASE_URL: 'http://127.0.0.1:8080/v1', TOKEN: 'fixture-only', ALLOW_LOCAL_LAB: '1' };
const compiled = new vm.Script(script.replace(/^import .+;\n/gm, '').replace(/^export /gm, '') +
  '\n({options,readListing,readSlots,createHold})');

function load(overrides = {}, slotIds = ids('slot',5000), response = {}) {
  const calls = [], checks = [];
  const {holdStatus = 201, holdBody = {id:'hold-fixture'}, bookingStatus = 201} = response;
  const exec = {scenario:{iterationInTest:0}};
  const read = (method, url, body, params) => {
    calls.push({method,url,body,params});
    return {status: method === 'GET' ? 200 : url.endsWith('/holds') ? holdStatus : bookingStatus,
            json: field => holdBody[field]};
  };
  const context = vm.createContext({
    __ENV: {...env,...overrides}, exec,
    open: f => JSON.stringify(f === './listing-ids.json' ? ids('listing',100) : slotIds),
    http: {get: (u,p) => read('GET',u,null,p),post: (u,b,p) => read('POST',u,b,p)},
    check: (r, predicates) => checks.push(...Object.values(predicates).map(fn => fn(r))),
  });
  const app = compiled.runInContext(context,{timeout:1000});
  return {app,calls,checks,exec};
}
for (const base of ['https://example.invalid','http://localhost:8080','http://127.0.0.1:8080@remote.invalid']) {
  assert.throws(() => load({BASE_URL:base}),/explicitly enabled/);
}
assert.throws(() => load({ALLOW_LOCAL_LAB:'0'}),/explicitly enabled/);
assert.throws(() => load({TOKEN:''}),/synthetic lab token/);
assert.throws(() => load({}, ids('slot',4999)),/distinct/);
assert.throws(() => load({}, Array(5000).fill('duplicate')),/distinct/);
const ok = load();
for (const [name, initial, peak, count] of [['listings',60,120,28800],['slots',30,60,14400],['holds',8,16,3840]]) {
  const stream = ok.app.options.scenarios[name];
  assert.equal(stream.startRate,initial);
  assert.equal(JSON.stringify(stream.stages.map(stage => [stage.duration,stage.target])),JSON.stringify([['1m',initial],['1m',peak],['2m',peak],['1m',initial]]));
  let rate = initial, scheduled = 0;
  for (const {duration,target} of stream.stages) {
    scheduled += (rate+target)/2*parseInt(duration,10)*60;
    rate = target;
  }
  assert.equal(scheduled,count);
}
ok.app.readListing(); ok.app.readSlots();
for (const index of [0,1,4]) { ok.exec.scenario.iterationInTest = index; ok.app.createHold(); }
assert.equal(ok.calls.length,7);
assert.equal(ok.calls[0].url,env.BASE_URL+'/listings/listing-0');
assert.equal(ok.calls[1].url,env.BASE_URL+'/listings/listing-0/slots');
assert.deepEqual(ok.calls.filter(c => c.url.endsWith('/holds')).map(c => JSON.parse(c.body).slot_id),['slot-0','slot-1','slot-4']);
assert.deepEqual(ok.calls.filter(c => c.url.endsWith('/bookings')).map(c => JSON.parse(c.body).hold_id),['hold-fixture','hold-fixture']);
assert.ok(ok.calls.every(c => c.params.redirects === 0));
assert.ok(ok.checks.every(Boolean));
ok.exec.scenario.iterationInTest = 5000;
assert.throws(() => ok.app.createHold(),/exhausted/);
const conflict = load({},ids('slot',5000),{holdStatus:409});
conflict.app.createHold();
assert.equal(conflict.calls.length,1);
assert.deepEqual(conflict.checks,[false]);
console.log('PASS: k6-shaped offline mock, workload counts, fixture validation, correlation and loopback guard');

const edge = JSON.parse(readFileSync(new URL('./edge-cases.json', import.meta.url)));
for (const example of edge.l58) {
  const {app,calls,checks} = load({}, undefined, example);
  if (example.error) assert.throws(() => app.createHold(), {message:example.error}, example.name);
  else app.createHold();
  assert.deepEqual(calls.map(call => call.url.slice(env.BASE_URL.length)), example.outboundPaths, example.name);
  assert.deepEqual(checks, example.checks, example.name);
}
console.log(`PASS: ${edge.l58.length} mocked response-contract cases`);
