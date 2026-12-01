# Blobbit Pocket Pet

A 90s-style virtual pet you hatch, feed and raise, as an installable web app.

## Play

Open the GitHub Pages address on your phone, then:

- **Android (Chrome):** tap **Install app** in the App section, or use the browser menu and choose **Install app**.
- **iPhone (Safari):** tap **Share**, then **Add to Home Screen**.

After the first visit it works offline.

## Alerts

Tap **Turn on alerts**. You get an alert when your pet gets hungry, bored, sick, messy or calls for you, while the app is open or running in the background. A phone usually stops background apps after a few minutes, so alerts can't arrive once the app is fully closed. That would need a push server.

## Moving your pet

Saves stay on each device. Use **Move your pet** on the page: make a save code on one device and load it on another.

## Files

- `index.html`: the whole game
- `sw.js`: offline cache and alert clicks
- `manifest.webmanifest` and `icon-*.png`: home-screen install

## Editing

The game lives in `src/blobbit.html`. Run `python3 make_app.py` to rebuild `index.html`, the icons and the service worker, then commit. Bump `CACHE` in `make_app.py` so installed copies pick up the change.
