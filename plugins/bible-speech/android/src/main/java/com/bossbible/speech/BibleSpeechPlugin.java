package com.bossbible.speech;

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
    private Runnable whenReady = null;

    @Override
    public void load() {
        tts = new TextToSpeech(getContext(), status -> {
            if (status != TextToSpeech.SUCCESS) return;
            configure();
            Runnable r;
            synchronized (lock) {
                ready = true;
                r = whenReady;
                whenReady = null;
            }
            if (r != null) r.run();
        });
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
            if (!ready) { whenReady = r; return; }
        }
        r.run();
    }

    @PluginMethod
    public void play(PluginCall call) {
        List<String[]> items = parse(call.getArray("items"));
        Float r = call.getFloat("rate", 1.0f);
        rate = r == null ? 1.0f : r;
        runWhenReady(() -> {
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
            whenReady = null;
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

    @Override
    protected void handleOnDestroy() {
        if (tts != null) {
            tts.stop();
            tts.shutdown();
        }
    }
}
