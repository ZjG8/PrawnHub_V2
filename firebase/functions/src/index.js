const { HttpsError, onCall } = require('firebase-functions/v2/https');
const { getAuth } = require('firebase-admin/auth');
const { initializeApp } = require('firebase-admin/app');
const { getDatabase } = require('firebase-admin/database');

const app = initializeApp({ databaseURL: 'https://prawnhub-a5eca-default-rtdb.asia-southeast1.firebasedatabase.app' });

const validRole = (value) => value === 'admin' || value === 'farmer';
const validEmail = (value) => typeof value === 'string' && value.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
const validUid = (value) => typeof value === 'string' && /^[A-Za-z0-9_-]{1,128}$/.test(value);

exports.provisionAccount = onCall(async (request) => {
  const caller = request.auth;
  if (!caller || caller.token.role !== 'admin' || caller.token.enabled !== true) {
    throw new HttpsError('permission-denied', 'An enabled administrator claim is required.');
  }
  const { email, uid, role, enabled } = request.data || {};
  const usesUid = uid !== undefined;
  const usesEmail = email !== undefined;
  if (!validRole(role) || typeof enabled !== 'boolean' || usesUid === usesEmail || (usesUid && !validUid(uid)) || (usesEmail && !validEmail(email))) {
    throw new HttpsError('invalid-argument', 'Provide exactly one valid uid or email, role, and enabled.');
  }

  const auth = getAuth();
  let account;
  try {
    account = usesUid ? await auth.getUser(uid) : await auth.getUserByEmail(email);
  } catch (error) {
    if (error.code !== 'auth/user-not-found' || !usesEmail) {
      throw new HttpsError('internal', 'Account provisioning failed.');
    }
    account = await auth.createUser({ email, disabled: !enabled });
  }
  await auth.updateUser(account.uid, { disabled: !enabled });
  await auth.setCustomUserClaims(account.uid, { ...(account.customClaims || {}), role, enabled });
  await getDatabase(app).ref(`users/${account.uid}`).update({
    uid: account.uid,
    email: account.email || email || '',
    role,
    status: enabled ? 'active' : 'disabled',
    registeredAt: new Date().toISOString()
  });
  return { uid: account.uid, role, enabled };
});
