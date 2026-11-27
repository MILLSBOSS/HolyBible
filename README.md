# Holy Bible — Young's Literal Translation

A free Bible reader app for iPhone and Android, plus a printable copy of the full Bible.
The text is Robert Young's word-for-word translation of the Hebrew and Greek (1862, revised 1898), which is public domain.

**Features:** all 66 books, works with no internet, save pages with a ribbon bookmark, highlight verses in four colours, a "My Bible" list of saved pages and highlights, full-text search, text size, and White, Paper or Night pages.

---

## 📱 Use it on iPhone (free, no App Store)

1. Open **https://millsboss.github.io/HolyBible/** in **Safari**.
2. Tap the **Share** button (square with an arrow).
3. Tap **Add to Home Screen**, then **Add**.

"Holy Bible" now has its own icon and opens full screen like a normal app.
After the first time, it also works with no internet.

> This works on Android too: open the link in Chrome, tap ⋮, then **Add to Home screen** or **Install app**.

## 🤖 Android app file (.apk)

Every change to the app automatically builds a new Android file.
Go to the **Actions** tab, open the latest **Android app** run, and download **HolyBible-YLT-android** under *Artifacts*.
Unzip it, send `app-debug.apk` to your phone, and tap it to install.

## 🍎 App Store / TestFlight version (no Mac needed)

The workflow **iPhone app to TestFlight** builds the iPhone app on GitHub's Macs and uploads it with Apple's App Store Connect API.

One-time setup:

1. Join the **Apple Developer Program** ($99/year) at developer.apple.com.
2. In **App Store Connect → Apps → +**, create a new app with Bundle ID **com.bossbible.ylt**.
   Register the ID under Certificates, IDs & Profiles → Identifiers if it isn't offered.
3. In **App Store Connect → Users and Access → Integrations → App Store Connect API**, create a key with **Admin** access.
   Note the **Key ID** and **Issuer ID**, and download the `.p8` file. You can download it only once.
4. Find your **Team ID** at developer.apple.com → Account → Membership.
5. In this repo, go to **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `APPLE_TEAM_ID`: your Team ID
   - `ASC_KEY_ID`: the Key ID
   - `ASC_ISSUER_ID`: the Issuer ID
   - `ASC_KEY_P8`: open the `.p8` file in a text editor and paste all of it
6. Go to **Actions → iPhone app to TestFlight → Run workflow**.

After about 15–30 minutes the build appears in **TestFlight** in App Store Connect.
Install Apple's **TestFlight** app on your iPhone to use it, or submit it for App Store review from App Store Connect.

## 🖨️ Printable book

`print/Holy_Bible_Youngs_Literal_Translation.pdf`: 637 letter-size pages, two columns. Print double-sided.

## Project layout

| Folder | What it is |
|---|---|
| `docs/` | The app itself (also the website served by GitHub Pages) |
| `ios/`, `android/` | Native app projects (Capacitor) |
| `assets/` | Icon and splash screen artwork |
| `print/` | Printable PDF |

To change the app, edit the files in `docs/`, then commit. The website updates by itself.
To build locally, run `npm install && npx cap sync`, then `npx cap open ios` or `npx cap open android`.

Font: Crimson Text (SIL Open Font License). App framework: Capacitor (MIT).
