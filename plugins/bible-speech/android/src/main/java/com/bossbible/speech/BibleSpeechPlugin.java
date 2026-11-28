package com.bossbible.speech;

import android.content.Intent;
import android.content.pm.PackageManager;
import android.media.AudioAttributes;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import org.json.JSONObject;

/**
 * Read-aloud engine for the Holy Bible app.
 * - Speaks on the accessibility audio channel (the one screen readers use), which Android
 *   keeps playing during phone calls.
 * - Hands the whole reading queue to the system speech engine, so reading continues while
 *   the app is in the background.
 */
@CapacitorPlugin(name = "BibleSpeech")
public class BibleSpeechPlugin extends Plugin {

    private TextToSpeech tts;
    private boolean ready = false;
    private final Object lock = new Object();
    private final List<String[]> queue = new ArrayList<>(); // {id, text}; first = current
    private int gen = 0;
    private String currentId = null;
    private float rate = 1.0f;
    private final List<Runnable> whenReady = new ArrayList<>();
    private String voiceName = null;
    private boolean usingGoogle = false;
    private static final String GOOGLE_TTS = "com.google.android.tts";

    @Override
    public void load() {
        // Use Google's voices ("Speech Services by Google") when they are on the phone.
        try {
            getContext().getPackageManager().getPackageInfo(GOOGLE_TTS, 0);
            usingGoogle = true;
        } catch (PackageManager.NameNotFoundException e) {
            usingGoogle = false;
        }
        TextToSpeech.OnInitListener onInit = status -> {
            if (status != TextToSpeech.SUCCESS) return;
            configure();
            List<Runnable> rs;
            synchronized (lock) {
                ready = true;
                rs = new ArrayList<>(whenReady);
                whenReady.clear();
            }
            for (Runnable r : rs) r.run();
        };
        tts = usingGoogle ? new TextToSpeech(getContext(), onInit, GOOGLE_TTS) : new TextToSpeech(getContext(), onInit);
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override
            public void onStart(String uid) {
                String id = idFor(uid);
                if (id == null) return;
                synchronized (lock) { currentId = id; }
                JSObject ret = new JSObject();
                ret.put("id", id);
                notifyListeners("start", ret);
            }

            @Override
            public void onDone(String uid) {
                String id = idFor(uid);
                if (id == null) return;
                boolean empty;
                synchronized (lock) {
                    int i = indexOf(id);
                    if (i >= 0) queue.subList(0, i + 1).clear();
                    empty = queue.isEmpty();
                    if (empty) currentId = null;
                }
                if (empty) notifyListeners("end", new JSObject());
            }

            @Override
            public void onError(String uid) {
                // Skip a verse the engine could not read instead of stopping.
                onDone(uid);
            }
        });
    }

    private void configure() {
        // Accessibility usage: plays during calls, like a screen reader.
        tts.setAudioAttributes(new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_ACCESSIBILITY)
            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
            .build());
        tts.setLanguage(Locale.US);
        try {
            Voice best = null;
            for (Voice v : tts.getVoices()) {
                if (!"en".equals(v.getLocale().getLanguage()) || !"US".equals(v.getLocale().getCountry())) continue;
                if (v.isNetworkConnectionRequired()) continue;
                if (v.getFeatures() != null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED)) continue;
                if (best == null || v.getQuality() > best.getQuality()) best = v;
            }
            if (best != null) tts.setVoice(best);
        } catch (Exception ignored) {}
    }

    private String idFor(String uid) {
        int k = uid.indexOf(':');
        if (k < 0) return null;
        synchronized (lock) {
            if (!String.valueOf(gen).equals(uid.substring(0, k))) return null;
        }
        return uid.substring(k + 1);
    }

    private int indexOf(String id) {
        for (int i = 0; i < queue.size(); i++) if (queue.get(i)[0].equals(id)) return i;
        return -1;
    }

    private static List<String[]> parse(JSArray arr) {
        List<String[]> out = new ArrayList<>();
        if (arr == null) return out;
        for (int i = 0; i < arr.length(); i++) {
            JSONObject o = arr.optJSONObject(i);
            if (o == null) continue;
            String id = o.optString("id", null), text = o.optString("text", null);
            if (id != null && text != null) out.add(new String[] { id, text });
        }
        return out;
    }

    private void applyVoice() {
        if (voiceName == null || voiceName.isEmpty()) return;
        try {
            for (Voice v : tts.getVoices()) {
                if (v.getName().equals(voiceName)) { tts.setVoice(v); return; }
            }
        } catch (Exception ignored) {}
    }

    private void speakAll(List<String[]> items, int g) {
        tts.setSpeechRate(rate);
        for (String[] it : items) {
            Bundle p = new Bundle();
            String uid = g + ":" + it[0];
            p.putString(TextToSpeech.Engine.KEY_PARAM_UTTERANCE_ID, uid);
            tts.speak(it[1], TextToSpeech.QUEUE_ADD, p, uid);
        }
    }

    private void runWhenReady(Runnable r) {
        synchronized (lock) {
            if (!ready) { whenReady.add(r); return; }
        }
        r.run();
    }

    @PluginMethod
    public void play(PluginCall call) {
        List<String[]> items = parse(call.getArray("items"));
        Float r = call.getFloat("rate", 1.0f);
        rate = r == null ? 1.0f : r;
        String vn = call.getString("voice", "");
        runWhenReady(() -> {
            if (vn != null && !vn.isEmpty() && !vn.equals(voiceName)) { voiceName = vn; applyVoice(); }
            else if ((vn == null || vn.isEmpty()) && voiceName != null) { voiceName = null; configure(); }
            int g;
            synchronized (lock) {
                gen++;
                g = gen;
                queue.clear();
                queue.addAll(items);
                currentId = null;
            }
            tts.stop();
            speakAll(items, g);
        });
        call.resolve();
    }

    @PluginMethod
    public void append(PluginCall call) {
        List<String[]> items = parse(call.getArray("items"));
        runWhenReady(() -> {
            int g;
            synchronized (lock) {
                queue.addAll(items);
                g = gen;
            }
            speakAll(items, g);
        });
        call.resolve();
    }

    @PluginMethod
    public void stop(PluginCall call) {
        synchronized (lock) {
            gen++;
            queue.clear();
            currentId = null;
        }
        if (tts != null) tts.stop();
        call.resolve();
    }

    @PluginMethod
    public void getState(PluginCall call) {
        JSObject ret = new JSObject();
        synchronized (lock) {
            ret.put("speaking", !queue.isEmpty());
            if (currentId != null) ret.put("id", currentId);
        }
        call.resolve(ret);
    }

    /** English voices from the speech engine (Google's when installed). */
    @PluginMethod
    public void getVoices(PluginCall call) {
        runWhenReady(() -> {
            JSArray list = new JSArray();
            String best = null;
            int bestQ = -1;
            try {
                for (Voice v : tts.getVoices()) {
                    if (!"en".equals(v.getLocale().getLanguage())) continue;
                    if (v.getFeatures() != null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED)) continue;
                    JSObject o = new JSObject();
                    o.put("id", v.getName());
                    o.put("name", v.getName());
                    o.put("lang", v.getLocale().toLanguageTag());
                    o.put("quality", v.getQuality());
                    o.put("network", v.isNetworkConnectionRequired());
                    list.put(o);
                    if ("US".equals(v.getLocale().getCountry()) && !v.isNetworkConnectionRequired() && v.getQuality() > bestQ) {
                        bestQ = v.getQuality();
                        best = v.getName();
                    }
                }
            } catch (Exception ignored) {}
            JSObject ret = new JSObject();
            ret.put("voices", list);
            ret.put("platform", "android");
            ret.put("google", usingGoogle);
            if (best != null) ret.put("best", best);
            call.resolve(ret);
        });
    }

    @PluginMethod
    public void requestPersonalVoice(PluginCall call) {
        JSObject ret = new JSObject();
        ret.put("status", "unsupported");
        call.resolve(ret);
    }

    /** Opens Android's text-to-speech settings (to install more Google voices). */
    @PluginMethod
    public void openSettings(PluginCall call) {
        Intent i = new Intent("com.android.settings.TTS_SETTINGS");
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try {
            getContext().startActivity(i);
        } catch (Exception e) {
            try {
                Intent j = new Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA);
                j.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                if (usingGoogle) j.setPackage(GOOGLE_TTS);
                getContext().startActivity(j);
            } catch (Exception ignored) {}
        }
        call.resolve();
    }

    @Override
    protected void handleOnDestroy() {
        if (tts != null) {
            tts.stop();
            tts.shutdown();
        }
    }
}
