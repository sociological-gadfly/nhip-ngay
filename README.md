# Nhịp ngày

*Nhịp ngày* is Vietnamese for "the day's rhythm". It is a small, quiet planner for Android that tells you one thing at a time: what to do next, when to do it, or that it's time to rest.

![Nhịp ngày in the morning and in the evening](docs/day-and-night.png)

## Why it exists

Most habit apps turn a day into a game, with points, streaks and a pet that sulks when you miss Tuesday. This one doesn't. Nothing is lost when a day goes badly, and tomorrow starts clean.

It was made for one person and one phone. It isn't for sale and it isn't trying to grow. But every home needs a name on the door, and this is the door.

## What it does

- **One line is enough.** Type `Plan lesson 1h tomorrow 9am #teaching` or `Walk 20m every day`. It understands some Vietnamese too, such as `ngày mai`, `lúc 9h` and `30p`.
- **One suggestion, with its reason.** After about ten finished tasks it learns which hours suit which work, and when your guesses about time run short.
- **Rest counts.** It suggests a pause after a long stretch, and winds the day down in the evening.
- **Routines, one at a time.** It offers them from what you say matters and from what you already repeat.
- **Shopping until payday.** Paste a list, see the total in đồng, and put it on your calendar for the day you're paid.
- **Your calendar.** It plans around your events, adds and deletes entries when you tap, and finds ones that are doubled or clash.
- **Two widgets.** One shows what to do next, the other your shopping list.

## The house

The rooftops are Saigon tube houses, with their water tanks, tangled cables and faded yellow walls. The sky follows the clock, and windows light up in the evening.

The creature on the ledge is a *thạch sùng*, the house gecko that lives on nearly every wall in Vietnam. It marks the time by walking from morning to night. It doesn't need feeding.

## Privacy

Tasks, lists and habits stay on the phone. There is no account, no tracking and no server. The app goes online for one thing only: to read this repository and see whether there's an update. Calendar entries travel through the phone's own calendar account, as they always do.

## Installing

Download [`Nhip-ngay.apk`](download/Nhip-ngay.apk) on an Android phone (Android 8 or later) and open it. Android will ask you to allow the install, because the app isn't from a store. On Samsung phones, Auto Blocker may need to be off for a moment.

After that, most updates arrive inside the app: it shows "Update ready", and one tap takes it. Every update is signed, and the app refuses one that isn't.

## For whoever opens the bonnet

| Where | What |
|---|---|
| `page/` | Everything you see: one HTML file, its signature, and a note on the latest version |
| `src/main/` | The Android side: reminders, widgets, calendar, updates |
| `tests/` | A simulated day, run in Chrome with a stand-in phone |
| `build.sh` | Builds the app with plain tools, without Gradle or Android Studio |
| `sign.sh` | Signs a new page |

To build it on Ubuntu:

```
sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 openjdk-21-jdk
./build.sh
```

The signing key isn't here, and shouldn't be. Without one, `build.sh` makes a new key, and your copy becomes its own app with its own updates. In that case, point `HOME` in `Fresh.java` at your own repository.

## Thanks

The lettering is [Phudu](https://github.com/duongtrtype/DTPhudu), inspired by Vietnamese street signs, and [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro). Both are under the SIL Open Font License, included in `fonts/`. The code was written with Claude.
