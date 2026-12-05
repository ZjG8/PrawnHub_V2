const fs = require('fs');
const path = require('path');
const { assertFails, assertSucceeds, initializeTestEnvironment } = require('@firebase/rules-unit-testing');

const rules = fs.readFileSync(path.join(__dirname, '..', 'database.rules.json'), 'utf8');
let env;
const admin = { uid: 'admin-1', claims: { role: 'admin', enabled: true } };
const farmer = { uid: 'farmer-1', claims: { role: 'farmer', enabled: true } };
const disabled = { uid: 'disabled-1', claims: { role: 'admin', enabled: false } };
const noRole = { uid: 'norole-1', claims: { enabled: true } };
// RulesTestContext.database() creates a correctly initialized, emulator-bound app.
// Do not pass its internal app object to the modular SDK: it is not the default app.
const databaseFor = (identity) => env.authenticatedContext(identity.uid, identity.claims).database();
const anonymousDatabase = () => env.unauthenticatedContext().database();
const write = (database, target, value) => database.ref(target).set(value);
const read = (database, target) => database.ref(target).once('value');

before(async () => {
  env = await initializeTestEnvironment({ projectId: 'prawnhub-stage2-rules', database: { rules } });
});
after(async () => env.cleanup());
afterEach(async () => env.clearDatabase());

describe('PrawnHub Stage 2 RTDB Rules', () => {
  it('denies unauthenticated protected reads and writes', async () => {
    await assertFails(read(anonymousDatabase(), 'ShrimpHub/temperature'));
    await assertFails(write(anonymousDatabase(), 'ShrimpHub/temperature', 29));
    await assertFails(write(anonymousDatabase(), 'settings/feed_time', '08:00'));
  });

  it('allows enabled admin validated settings but rejects invalid settings', async () => {
    await assertSucceeds(read(databaseFor(admin), 'ShrimpHub/temperature'));
    await assertSucceeds(write(databaseFor(admin), 'settings/feed_time', '08:30'));
    await assertSucceeds(write(databaseFor(admin), 'thresholds/maxTemperature', 33));
    await assertFails(write(databaseFor(admin), 'settings/feed_time', '25:99'));
  });

  it('allows farmer requests but prevents status and feeder acknowledgement forgery', async () => {
    await assertSucceeds(write(databaseFor(farmer), 'ShrimpHub/control/requests/pump1', true));
    await assertSucceeds(write(databaseFor(farmer), 'ShrimpHub/feeder/feedNow', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/status/pump1', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/feeder/commandStatus', 'completed'));
  });

  it('allows authenticated farmers to read and write only the four direct pump keys', async () => {
    for (const pump of ['pump1', 'pump2', 'pump3', 'pump4']) {
      const path = `ShrimpHub/control/${pump}`;
      await assertSucceeds(write(databaseFor(farmer), path, true));
      await assertSucceeds(read(databaseFor(farmer), path));
      await assertSucceeds(write(databaseFor(farmer), path, false));
      await assertSucceeds(read(databaseFor(farmer), path));
    }
    await assertFails(write(anonymousDatabase(), 'ShrimpHub/control/pump1', true));
    await assertFails(read(anonymousDatabase(), 'ShrimpHub/control/pump1'));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/filter', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/aerator', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/pump5', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/pump3', 'on'));
  });

  it('denies disabled and no-role users', async () => {
    await assertFails(write(databaseFor(disabled), 'ShrimpHub/control/requests/pump1', true));
    await assertFails(write(databaseFor(noRole), 'ShrimpHub/control/requests/pump1', true));
    await assertFails(write(databaseFor(disabled), 'ShrimpHub/control/pump1', true));
    await assertFails(write(databaseFor(noRole), 'ShrimpHub/control/pump1', true));
  });

  it('denies farmer admin-only writes and role changes', async () => {
    await assertFails(write(databaseFor(farmer), 'settings/feed_time', '08:30'));
    await assertFails(write(databaseFor(farmer), 'thresholds/maxTemperature', 33));
    await assertFails(write(databaseFor(farmer), 'growth/status', 'harvested'));
    await assertFails(write(databaseFor(farmer), 'users/farmer-1/role', 'admin'));
  });

  it('allows enabled admins to create validated cultures and append measurements only', async () => {
    const culture = {
      culture_id: 'culture-unique', start_date: '2026-12-04', status: 'active', created_at: 1000,
      initial_measurement: { doc: 0, measurement_date: '2026-12-04', min_weight_g: 0.8, max_weight_g: 1.2,
        min_unit: 'mg', max_unit: 'g', sample_count: 8, notes: 'initial' },
      measurements: {}
    };
    await assertSucceeds(write(databaseFor(admin), 'growth/cultures/culture-unique', culture));
    await assertFails(write(databaseFor(admin), 'growth/cultures/culture-unique', { ...culture, culture_id: 'other' }));
    await assertFails(write(databaseFor(admin), 'growth/cultures/invalid', { ...culture, culture_id: 'invalid', initial_measurement: { ...culture.initial_measurement, doc: 1 } }));
    await assertFails(write(databaseFor(farmer), 'growth/cultures/farmer-culture', { ...culture, culture_id: 'farmer-culture' }));
    await assertFails(write(databaseFor(disabled), 'growth/cultures/disabled-culture', { ...culture, culture_id: 'disabled-culture' }));
    await assertFails(write(anonymousDatabase(), 'growth/cultures/anonymous-culture', { ...culture, culture_id: 'anonymous-culture' }));
    const measurement = { culture_id: 'culture-unique', doc: 2, measurement_date: '2026-12-06', min_weight_g: 1.1,
      max_weight_g: 1.4, min_unit: 'g', max_unit: 'g', created_at: 2000 };
    await assertSucceeds(write(databaseFor(admin), 'growth/cultures/culture-unique/measurements/measurement-1', measurement));
    await assertFails(write(databaseFor(admin), 'growth/cultures/culture-unique/measurements/measurement-1', measurement));
    await assertFails(write(databaseFor(farmer), 'growth/cultures/culture-unique/status', 'harvested'));
    await assertSucceeds(databaseFor(admin).ref().update({
      'growth/cultures/culture-unique/status': 'harvested',
      'growth/cultures/culture-unique/harvested_at': 3000
    }));
  });

  it('denies invalid relays, malformed commands, and multipath bypasses', async () => {
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/requests/pump3', true));
    await assertFails(write(databaseFor(farmer), 'ShrimpHub/control/requests/pump1', 'on'));
    await assertFails(databaseFor(farmer).ref().update({
      'ShrimpHub/control/requests/pump1': true,
      'settings/feed_time': '08:30'
    }));
  });
});
