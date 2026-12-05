# PrawnHub V2 — Feed Control Text Diagram

## Manual feed flow

```text
Farmer Dashboard
    |
    | Tap "FEED NOW"
    v
DashboardActivity.bindControls()
    |
    | if feederRunning == false
    v
Firebase write
    /ShrimpHub/feeder/feedNow = true
    |
    +-- Write rejected (no Firebase-authenticated user)
    |       |
    |       v
    |   "Feed request failed."
    |
    +-- Write accepted
            |
            v
ESP32 readFeedControlFromFirebase()
    |
    | Reads /ShrimpHub/feeder/feedNow
    v
requestFeed("manual")
    |
    v
startFeeding(feedAmount, "manual")
    |
    +-- /ShrimpHub/feeder/feeding = true
    |
    v
Stepper motor dispenses feed
    |
    v
finishFeeding()
    |
    +-- /ShrimpHub/feeder/feedNow = false
    +-- /ShrimpHub/feeder/feeding = false
    +-- /ShrimpHub/feeder/feedCount = feedCount + 1
    +-- /ShrimpHub/feeder/feedAmount = dispensed step count
    +-- /ShrimpHub/feeder/lastFeedTime = completion time
```

## Dashboard status flow

```text
/ShrimpHub/feeder listener
    |
    +-- feeding == true  -> Status: Feeding; FEED NOW disabled
    +-- feeding == false -> Status: Ready; FEED NOW enabled
    +-- lastFeedTime     -> Last feed: <value>
    +-- feedAmount       -> Feed amount: <value> g
    +-- feedCount        -> Feed count: <value>
    +-- listener denied  -> Status: Unavailable; FEED NOW disabled
```

## Expected Firebase structure

```text
/ShrimpHub
  /feeder
    feedNow: false               # App sets true to request a manual feed
    feeding: false               # ESP32 sets while dispensing
    feedAmount: 512              # ESP32 step count / configured amount
    feedCount: 0                 # Incremented by ESP32 after a feed
    lastFeedTime: "--"           # Written by ESP32 after a feed
    autoFeedEnabled: false       # Schedule enabled/disabled
    feedHour1: 8                 # First scheduled feed hour
    feedMinute1: 0               # First scheduled feed minute
```

## Access requirement

```text
Firebase rules: .write = auth != null

Farmer role selected without Firebase sign-in
    -> FirebaseAuth.currentUser == null
    -> feedNow write is denied
    -> dashboard shows "Feed request failed."

Authenticated Firebase user
    -> feedNow write may proceed
    -> ESP32 can process the request
```

## Related system-control mismatch

```text
The feeder path matches the ESP32 firmware exactly:
    Android: /ShrimpHub/feeder/feedNow
    ESP32:   /ShrimpHub/feeder/feedNow

Pump controls require separate alignment:
    Android writes: pump1, pump2, pump3, pump4
    ESP32 reads:    pump1, pump2, filter, aerator
```
