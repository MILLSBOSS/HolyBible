import Foundation
import UIKit
import Capacitor
import AVFoundation

/// Read-aloud engine for the Holy Bible app.
/// - Holds the whole reading queue natively, so reading continues while the app is in the
///   background (for example while the Phone app is open during a call).
/// - Uses a mixable "spoken audio" session, which iOS allows to play during a phone call,
///   and re-activates itself if a call or alarm interrupts it.
@objc(BibleSpeechPlugin)
public class BibleSpeechPlugin: CAPPlugin, CAPBridgedPlugin, AVSpeechSynthesizerDelegate {
    public let identifier = "BibleSpeechPlugin"
    public let jsName = "BibleSpeech"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "play", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "append", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stop", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getState", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getVoices", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "requestPersonalVoice", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "openSettings", returnType: CAPPluginReturnPromise)
    ]

    private let synth = AVSpeechSynthesizer()
    private var queue: [(id: String, text: String)] = []   // items not yet finished, first = current
    private var tags: [ObjectIdentifier: (gen: Int, id: String)] = [:]
    private var gen = 0
    private var currentId: String?
    private var rate: Float = 1.0
    private var voice: AVSpeechSynthesisVoice?
    private var retryWork: DispatchWorkItem?

    override public func load() {
        synth.delegate = self
        synth.usesApplicationAudioSession = true
        voice = BibleSpeechPlugin.bestVoice()
        NotificationCenter.default.addObserver(self, selector: #selector(onInterruption(_:)),
                                               name: AVAudioSession.interruptionNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(onMediaReset(_:)),
                                               name: AVAudioSession.mediaServicesWereResetNotification, object: nil)
    }

    // MARK: - Plugin methods

    @objc func play(_ call: CAPPluginCall) {
        let items = BibleSpeechPlugin.parse(call.getArray("items") ?? [])
        rate = call.getFloat("rate") ?? 1.0
        let voiceId = call.getString("voice") ?? ""
        DispatchQueue.main.async {
            self.voice = (voiceId.isEmpty ? nil : AVSpeechSynthesisVoice(identifier: voiceId)) ?? BibleSpeechPlugin.bestVoice()
            self.queue = items
            self.restart()
            call.resolve()
        }
    }

    @objc func append(_ call: CAPPluginCall) {
        let items = BibleSpeechPlugin.parse(call.getArray("items") ?? [])
        DispatchQueue.main.async {
            let wasEmpty = self.queue.isEmpty
            self.queue.append(contentsOf: items)
            if wasEmpty { self.restart() } else { items.forEach { self.enqueue($0) } }
            call.resolve()
        }
    }

    @objc func stop(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            self.gen += 1
            self.queue.removeAll()
            self.tags.removeAll()
            self.currentId = nil
            self.retryWork?.cancel()
            self.synth.stopSpeaking(at: .immediate)
            try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation)
            call.resolve()
        }
    }

    @objc func getState(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            var ret: [String: Any] = ["speaking": !self.queue.isEmpty]
            if let id = self.currentId { ret["id"] = id }
            call.resolve(ret)
        }
    }

    /// English voices installed on this iPhone (Siri's own voice is not available to apps).
    @objc func getVoices(_ call: CAPPluginCall) {
        var list: [[String: Any]] = []
        for v in AVSpeechSynthesisVoice.speechVoices() where v.language.hasPrefix("en") {
            var personal = false
            if #available(iOS 17.0, *) {
                if v.voiceTraits.contains(.isNoveltyVoice) { continue }
                personal = v.voiceTraits.contains(.isPersonalVoice)
            }
            var q = "default"
            if v.quality == .enhanced { q = "enhanced" }
            if #available(iOS 16.0, *), v.quality == .premium { q = "premium" }
            list.append(["id": v.identifier, "name": v.name, "lang": v.language, "quality": q, "personal": personal])
        }
        let best = BibleSpeechPlugin.bestVoice()?.identifier ?? ""
        call.resolve(["voices": list, "platform": "ios", "best": best])
    }

    /// Ask to use the person's own Personal Voice (iOS 17+, set up in Settings > Accessibility > Personal Voice).
    @objc func requestPersonalVoice(_ call: CAPPluginCall) {
        if #available(iOS 17.0, *) {
            AVSpeechSynthesizer.requestPersonalVoiceAuthorization { status in
                let s: String
                switch status {
                case .authorized: s = "authorized"
                case .denied: s = "denied"
                case .unsupported: s = "unsupported"
                default: s = "notDetermined"
                }
                call.resolve(["status": s])
            }
        } else {
            call.resolve(["status": "unsupported"])
        }
    }

    /// Opens this app's page in Settings (iOS does not allow opening the Voices screen directly).
    @objc func openSettings(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if let url = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(url) }
            call.resolve()
        }
    }

    // MARK: - Speaking

    private func activateSession() -> Bool {
        let s = AVAudioSession.sharedInstance()
        do {
            // .mixWithOthers lets the reading start and keep going during a phone call.
            try s.setCategory(.playback, mode: .spokenAudio, options: [.mixWithOthers, .duckOthers])
            try s.setActive(true)
            return true
        } catch {
            return false
        }
    }

    /// Hand every remaining item to the synthesizer, starting from the current one.
    private func restart() {
        gen += 1
        tags.removeAll()
        retryWork?.cancel()
        if synth.isSpeaking || synth.isPaused { synth.stopSpeaking(at: .immediate) }
        guard !queue.isEmpty else { return }
        if !activateSession() { scheduleRetry(); return }
        queue.forEach { enqueue($0) }
    }

    private func enqueue(_ item: (id: String, text: String)) {
        let u = AVSpeechUtterance(string: item.text)
        if let v = voice { u.voice = v } else { u.voice = AVSpeechSynthesisVoice(language: "en-US") }
        u.rate = BibleSpeechPlugin.iosRate(rate)
        u.postUtteranceDelay = 0.05
        tags[ObjectIdentifier(u)] = (gen, item.id)
        synth.speak(u)
    }

    /// Try again shortly (used while a call or alarm is holding the audio).
    private func scheduleRetry(after seconds: Double = 1.5) {
        retryWork?.cancel()
        let work = DispatchWorkItem { [weak self] in
            guard let self = self, !self.queue.isEmpty else { return }
            if self.synth.isPaused, self.activateSession() {
                if !self.synth.continueSpeaking() { self.restart() }
            } else if !self.synth.isSpeaking {
                self.restart()
            }
        }
        retryWork = work
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds, execute: work)
    }

    @objc private func onInterruption(_ n: Notification) {
        guard let info = n.userInfo,
              let raw = info[AVAudioSessionInterruptionTypeKey] as? UInt,
              let type = AVAudioSession.InterruptionType(rawValue: raw) else { return }
        DispatchQueue.main.async {
            guard !self.queue.isEmpty else { return }
            // Began: a call or alarm took the audio. Ended: it gave it back.
            // Either way, try to keep reading as soon as iOS allows it.
            self.scheduleRetry(after: type == .began ? 1.0 : 0.3)
        }
    }

    @objc private func onMediaReset(_ n: Notification) {
        DispatchQueue.main.async { if !self.queue.isEmpty { self.restart() } }
    }

    // MARK: - AVSpeechSynthesizerDelegate

    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didStart utterance: AVSpeechUtterance) {
        guard let t = tags[ObjectIdentifier(utterance)], t.gen == gen else { return }
        currentId = t.id
        notifyListeners("start", data: ["id": t.id])
    }

    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        guard let t = tags.removeValue(forKey: ObjectIdentifier(utterance)), t.gen == gen else { return }
        if let i = queue.firstIndex(where: { $0.id == t.id }) { queue.removeSubrange(0...i) }
        if queue.isEmpty {
            currentId = nil
            notifyListeners("end", data: [:])
            try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation)
        }
    }

    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didCancel utterance: AVSpeechUtterance) {
        tags.removeValue(forKey: ObjectIdentifier(utterance))
    }

    // MARK: - Helpers

    private static func parse(_ arr: JSArray) -> [(id: String, text: String)] {
        return arr.compactMap { el in
            guard let o = el as? JSObject, let id = o["id"] as? String, let text = o["text"] as? String else { return nil }
            return (id, text)
        }
    }

    /// Match the app's 0.75x-1.5x scale to iOS's speech rate scale.
    private static func iosRate(_ r: Float) -> Float {
        let base = AVSpeechUtteranceDefaultSpeechRate
        let v = r >= 1 ? base + (r - 1) * 0.25 : base * r
        return min(max(v, AVSpeechUtteranceMinimumSpeechRate), AVSpeechUtteranceMaximumSpeechRate)
    }

    /// Prefer a downloaded Premium or Enhanced US English voice, then any US English voice.
    private static func bestVoice() -> AVSpeechSynthesisVoice? {
        var en = AVSpeechSynthesisVoice.speechVoices().filter { $0.language == "en-US" }
        if #available(iOS 17.0, *) {
            en = en.filter { !$0.voiceTraits.contains(.isNoveltyVoice) && !$0.voiceTraits.contains(.isPersonalVoice) }
        }
        if #available(iOS 16.0, *), let p = en.first(where: { $0.quality == .premium }) { return p }
        if let e = en.first(where: { $0.quality == .enhanced }) { return e }
        return AVSpeechSynthesisVoice(language: "en-US")
    }
}
