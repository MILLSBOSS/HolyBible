# Holy Bible — Young's Literal Translation

A free Bible reader app for iPhone, iPad and Android, plus a printable copy of the full Bible.
The text is Robert Young's word-for-word translation of the Hebrew and Greek (1862, revised 1898), which is public domain.

**Features:** all 66 books, works with no internet, **built-in read aloud** (uses the phone's own voice, follows along verse by verse, with speed control; in the iPhone and Android apps it keeps reading in the background and during phone calls; choose from Google's voices on Android or Apple's Premium voices on iPhone), save pages with a ribbon bookmark, highlight verses in four colours, a "My Bible" list of saved pages and highlights, full-text search, text size, and White, Paper or Night pages.

---

## 📦 Everything in one download

**[HolyBible-All-In-One.zip](../../releases/latest/download/HolyBible-All-In-One.zip)** contains both printable PDFs, the iPhone and Android app files, the source code, and a "START HERE" guide.

## 📱 Use it on iPhone (free, no App Store)

1. Open **https://millsboss.github.io/HolyBible/** in **Safari**.
2. Tap the **Share** button (square with an arrow).
3. Tap **Add to Home Screen**, then **Add**.

"Holy Bible" now has its own icon and opens full screen like a normal app.
After the first time, it also works with no internet.

## 📱 Use it on Android (free, nothing to download)

1. Open **https://millsboss.github.io/HolyBible/** in **Chrome**.
2. Tap the **Install** button at the top of the app,
   or tap **⋮** (top right) → **Add to Home screen** / **Install app**.

**Using Firefox?** Open the same link, tap **⋮** (top or bottom right) → **Install** (some versions say **Add to Home screen**), then tap **Add automatically**.

It gets its own icon, opens full screen, and works offline. The app's **Aa** settings also show these steps.

## 🖍️ Kids app: My Bible Storybook

30 Bible stories for children to **read**, **hear** ("Read to me") and **color**. Works on **iPhone, iPad and Android**. On iPad it supports **Apple Pencil**: press harder for a thicker line, and a resting hand is ignored. Kids pick a colored **paintbrush**, then **tap to fill** an area or **paint**. Paint **stays inside the lines** of the shape the child started in (the 🔒 Inside button turns this off). There are three brush sizes, a rainbow brush, an eraser and undo. Pictures save automatically, and the 💾 button saves the finished picture to Photos.

- **Website / home screen (free):** https://millsboss.github.io/HolyBible/kids/. Open it, then use **Add to Home Screen** (Safari Share button, or Chrome ⋮ menu).
- **iPhone app:** [Bible-Storybook-Kids.ipa](../../releases/latest/download/Bible-Storybook-Kids.ipa). Install it with Sideloadly, the same way as the Bible app.
- **Android app:** [Bible-Storybook-Kids.apk](../../releases/latest/download/Bible-Storybook-Kids.apk)
- Source: `docs/kids/` (the app) and `kids-app/` (iPhone/Android project). The App ID is `com.bossbible.kids`.

## ⬇️ App files: iPhone (.ipa) and Android (.apk)

Every change to the app automatically builds both files and posts them on the **[Releases](../../releases/latest)** page:

- **iPhone:** [HolyBible-YLT.ipa](../../releases/latest/download/HolyBible-YLT.ipa)
- **Android:** [HolyBible-YLT.apk](../../releases/latest/download/HolyBible-YLT.apk)

### Install the .ipa on iPhone (free)

Apple only runs apps signed with an Apple ID. **Sideloadly** (sideloadly.io, for Windows or Mac) signs the app with your own free Apple ID and installs it:

1. Install **Sideloadly** and **iTunes** (Windows: the version from apple.com, not the Microsoft Store one).
2. Plug your iPhone into the computer with a cable and tap **Trust** on the phone.
3. Drag `HolyBible-YLT.ipa` into Sideloadly, enter your Apple ID, and click **Start**.
4. On the iPhone, go to **Settings → General → VPN & Device Management**, tap your Apple ID, and tap **Trust**.
5. On iOS 16 or newer, also turn on **Settings → Privacy & Security → Developer Mode** and restart when asked.

With a free Apple ID, the app has to be re-signed every **7 days**. Run Sideloadly again (it can do this automatically over Wi-Fi). **AltStore** (altstore.io) works the same way.
With a paid developer account ($99/year), use the TestFlight route below instead, which has no 7-day limit.

### Install the .apk on Android

Download it on the phone, tap it, allow "install unknown apps" if asked, then tap **Install**.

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

`print/Holy_Bible_YLT_Compact_4-per-page.pdf`: the same book with 4 pages on each sheet. That makes 160 sheets, or 80 printed double-sided. The text is very small, about 4.7 pt.

`print/My_Bible_Storybook_Coloring_Book.pdf`: **kids' storybook**, 30 Bible stories from Creation to Easter retold in simple words, each followed by a full-page picture to color (64 pages). Made with `tools/kids-book/`.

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
