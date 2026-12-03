// Keeps the stories and pictures on the device so the app works offline.
const CACHE = 'bible-storybook-v3';
const FILES = ["./", "index.html", "stories.json", "manifest.webmanifest", "capacitor.js", "icon-180.png", "icon-192.png", "icon-512.png", "fonts/Andika-Regular.ttf", "fonts/Andika-Bold.ttf", "fonts/Chewy-Regular.ttf", "pics/ark.png", "pics/babel.png", "pics/basket.png", "pics/bush.png", "pics/children.png", "pics/coat.png", "pics/cover.png", "pics/creation.png", "pics/daniel.png", "pics/david.png", "pics/easter.png", "pics/egypt.png", "pics/elijah.png", "pics/fishers.png", "pics/garden.png", "pics/jericho.png", "pics/jonah.png", "pics/loaves.png", "pics/manger.png", "pics/palms.png", "pics/rainbow.png", "pics/redsea.png", "pics/ruth.png", "pics/samaritan.png", "pics/samuel.png", "pics/sheep.png", "pics/stars.png", "pics/storm.png", "pics/tablets.png", "pics/wisemen.png", "pics/zacchaeus.png"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request, {ignoreSearch: true}).then(hit => hit || fetch(e.request)));
});
