const test = require('node:test');
const assert = require('node:assert');
const { createApp } = require('../src/app');
const { createStore } = require('../src/store');

async function withServer(fn) {
  const server = createApp(createStore()).listen(0);
  const base = `http://127.0.0.1:${server.address().port}`;
  try { await fn(base); } finally { server.close(); }
}

test('home page loads', () => withServer(async (base) => {
  const res = await fetch(base + '/');
  assert.strictEqual(res.status, 200);
  assert.match(await res.text(), /Cats vs Dogs/);
}));

test('health endpoint reports ok', () => withServer(async (base) => {
  const body = await (await fetch(base + '/health')).json();
  assert.strictEqual(body.status, 'ok');
}));

test('voting increases the count', () => withServer(async (base) => {
  await fetch(base + '/vote/cats', { method: 'POST', redirect: 'manual' });
  await fetch(base + '/vote/dogs', { method: 'POST', redirect: 'manual' });
  await fetch(base + '/vote/dogs', { method: 'POST', redirect: 'manual' });
  assert.deepStrictEqual(await (await fetch(base + '/api/votes')).json(), { cats: 1, dogs: 2 });
}));

test('unknown animal is rejected', () => withServer(async (base) => {
  const res = await fetch(base + '/vote/birds', { method: 'POST', redirect: 'manual' });
  assert.strictEqual(res.status, 404);
}));
