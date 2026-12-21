"use client";

import { useState } from "react";
import { Volume2, VolumeX } from "lucide-react";

const LANG_TO_BCP47: Record<string, string> = {
  Auto: "en-IN",
  English: "en-IN",
  "தமிழ்": "ta-IN",
  "తెలుగు": "te-IN",
  "हिन्दी": "hi-IN",
};

export function ReadAloudButton({
  text,
  language,
}: {
  text: string;
  language: string;
}) {
  const [speaking, setSpeaking] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  function toggleSpeak() {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      setNotice("Speech synthesis unavailable in this browser.");
      return;
    }
    const synth = window.speechSynthesis;
    if (speaking) {
      synth.cancel();
      setSpeaking(false);
      return;
    }
    setNotice(null);
    synth.cancel();
    const utter = new SpeechSynthesisUtterance(text.slice(0, 600));
    utter.lang = LANG_TO_BCP47[language] || "en-IN";
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => {
      setSpeaking(false);
      setNotice("Voice output unavailable for this language.");
    };
    setSpeaking(true);
    synth.speak(utter);
  }

  return (
    <div className="inline-flex items-center gap-1.5">
      <button
        type="button"
        onClick={toggleSpeak}
        className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-light-secondary-container/90 dark:bg-teal-900/60 text-light-on-secondary-container dark:text-teal-100 text-[11px] font-semibold hover:opacity-90"
      >
        {speaking ? (
          <VolumeX className="w-3.5 h-3.5" />
        ) : (
          <Volume2 className="w-3.5 h-3.5" />
        )}
        <span>{speaking ? "Stop" : "Listen"}</span>
      </button>
      {notice && (
        <span className="text-[10.5px] text-amber-700 dark:text-amber-300">
          {notice}
        </span>
      )}
    </div>
  );
}
