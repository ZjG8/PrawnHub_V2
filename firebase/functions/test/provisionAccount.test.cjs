const assert = require('node:assert/strict');
const test = require('node:test');
const Module = require('node:module');
const functionPath = require.resolve('../src/index.js');

class MockHttpsError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

const loadHandler = (authApi, databaseApi = { ref: () => ({ update: async () => {} }) }) => {
  const originalLoad = Module._load;
  let initialized = 0;
  Module._load = (request, parent, isMain) => {
    if (request === 'firebase-functions/v2/https') return { HttpsError: MockHttpsError, onCall: (handler) => handler };
    if (request === 'firebase-admin/auth') return { getAuth: () => authApi };
    if (request === 'firebase-admin/database') return { getDatabase: () => databaseApi };
    if (request === 'firebase-admin/app') return { initializeApp: () => { initialized += 1; return {}; } };
    return originalLoad(request, parent, isMain);
  };
  delete require.cache[functionPath];
  try { return { handler: require(functionPath).provisionAccount, initialized }; }
  finally { Module._load = originalLoad; }
};

const trustedAdmin = { auth: { uid: 'trusted-admin', token: { role: 'admin', enabled: true } } };
const data = (overrides = {}) => ({ email: 'farmer@example.test', role: 'farmer', enabled: true, ...overrides });
const notFound = Object.assign(new Error('not found'), { code: 'auth/user-not-found' });

test('rejects unauthenticated, farmer, and disabled callers before accessing Auth', async () => {
  const calls = [];
  const { handler } = loadHandler({ getUserByEmail: async () => calls.push('lookup') });
  for (const request of [{ data: data() }, { auth: { uid: 'farmer', token: { role: 'farmer', enabled: true } }, data: data({ role: 'admin' }) }, { auth: { uid: 'disabled', token: { role: 'admin', enabled: false } }, data: data() }]) {
    await assert.rejects(handler(request), (error) => error.code === 'permission-denied');
  }
  assert.deepEqual(calls, []);
});

test('rejects invalid roles, identifiers, enabled values, and ambiguous identifiers', async () => {
  const { handler } = loadHandler({});
  const cases = [data({ role: 'owner' }), data({ enabled: 'true' }), data({ email: 'not-an-email' }), data({ uid: 'has spaces', email: undefined }), data({ uid: 'valid_uid', email: 'also@example.test' })];
  for (const requestData of cases) await assert.rejects(handler({ ...trustedAdmin, data: requestData }), (error) => error.code === 'invalid-argument');
});

test('creates only a missing email account and assigns managed claims', async () => {
  const calls = [];
  const databaseApi = { ref: (path) => ({ update: async (profile) => calls.push(['profile', path, profile]) }) };
  const authApi = {
    getUserByEmail: async () => { throw notFound; },
    createUser: async (input) => { calls.push(['createUser', input]); return { uid: 'created-1', customClaims: {} }; },
    updateUser: async (...input) => calls.push(['updateUser', input]),
    setCustomUserClaims: async (...input) => calls.push(['setCustomUserClaims', input])
  };
  const { handler } = loadHandler(authApi, databaseApi);
  assert.deepEqual(await handler({ ...trustedAdmin, data: data() }), { uid: 'created-1', role: 'farmer', enabled: true });
  assert.deepEqual(calls.slice(0, 3), [['createUser', { email: 'farmer@example.test', disabled: false }], ['updateUser', ['created-1', { disabled: false }]], ['setCustomUserClaims', ['created-1', { role: 'farmer', enabled: true }]]]);
  assert.equal(calls[3][0], 'profile');
  assert.equal(calls[3][1], 'users/created-1');
  assert.deepEqual({ uid: calls[3][2].uid, email: calls[3][2].email, role: calls[3][2].role, status: calls[3][2].status }, { uid: 'created-1', email: 'farmer@example.test', role: 'farmer', status: 'active' });
});

test('updates an existing account by uid and preserves unrelated custom claims', async () => {
  const calls = [];
  const authApi = {
    getUser: async (uid) => { calls.push(['getUser', uid]); return { uid, customClaims: { pondId: 'pond-7', role: 'farmer', enabled: false } }; },
    updateUser: async (...input) => calls.push(['updateUser', input]),
    setCustomUserClaims: async (...input) => calls.push(['setCustomUserClaims', input])
  };
  const { handler } = loadHandler(authApi);
  assert.deepEqual(await handler({ ...trustedAdmin, data: data({ email: undefined, uid: 'existing_1', role: 'admin', enabled: true }) }), { uid: 'existing_1', role: 'admin', enabled: true });
  assert.deepEqual(calls, [['getUser', 'existing_1'], ['updateUser', ['existing_1', { disabled: false }]], ['setCustomUserClaims', ['existing_1', { pondId: 'pond-7', role: 'admin', enabled: true }]]]);
});

test('does not expose Auth lookup errors', async () => {
  const { handler } = loadHandler({ getUserByEmail: async () => { throw Object.assign(new Error('secret backend detail'), { code: 'auth/internal-error' }); } });
  await assert.rejects(handler({ ...trustedAdmin, data: data() }), (error) => error.code === 'internal' && error.message === 'Account provisioning failed.');
});
