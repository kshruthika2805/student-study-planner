# Student Study Planner – StudyFlow

A responsive student planner with:
- Daily study schedules (date, subject, start/end time and notes)
- Exam reminders
- Assignment tracking (pending/completed, due date and priority)
- Progress report and CSV export
- Local browser storage, so entries remain on the same device/browser

## Run as a website
1. Extract the ZIP.
2. Open `index.html` in Chrome, or run a local server:
   - Install Node.js if needed.
   - In this folder run `npm install`
   - Run `npx serve .`
   - Open the local URL shown in the terminal.

## Build as an Android app with Capacitor
1. Install Node.js and Android Studio (including Android SDK).
2. In this folder run:
   ```bash
   npm install
   ```
3. The Capacitor web directory is `www`. Create it and copy the web files:
   ```powershell
   New-Item -ItemType Directory -Force www
   Copy-Item index.html, style.css, app.js www/
   ```
4. Add Android and sync:
   ```bash
   npx cap add android
   npx cap sync android
   npx cap open android
   ```
5. In Android Studio, wait for Gradle sync, then use **Build > Build Bundle(s) / APK(s) > Build APK(s)**.

## Notes
- This starter stores data locally on the device/browser using `localStorage`; it does not sync between devices.
- For a production reminder system, add native/local notifications and test them on physical Android devices.
- Do not delete the `www` folder after syncing; repeat the copy and `npx cap sync android` after web code changes.
