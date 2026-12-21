"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  ArrowUp,
  BookOpen,
  Briefcase,
  Building2,
  Bus,
  Compass,
  Copy,
  GraduationCap,
  ImagePlus,
  Info,
  Library,
  MapPin,
  Menu,
  Moon,
  Plus,
  Search,
  ShieldCheck,
  Sun,
  ThumbsDown,
  ThumbsUp,
  Ticket,
  UserCheck,
  X,
} from "lucide-react";
import {
  EvidenceItem,
  SourceEvidenceDrawer,
} from "@/components/SourceEvidenceDrawer";
import { TicketConfirmationCard } from "@/components/TicketConfirmationCard";
import { ReadAloudButton } from "@/components/VoiceControls";
import {
  FALLBACK_DIRECTORY,
  classifyLocalIntent,
  searchStaticCorpus,
} from "@/lib/publicData";

type HealthData = {
  status: string;
  corpus_documents: number;
};

type SearchResult = {
  doc_id: string;
  source_url: string;
  title: string;
  campus: string;
  category: string;
  page_number: number | null;
  retrieval_date: string;
  text: string;
};

type DirectoryItem = {
  id: string;
  name: string;
  institution: string;
  address: string;
  phone?: string;
  whatsapp?: string;
  email?: string;
  notes?: string;
  source_url: string;
};

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  citations?: EvidenceItem[];
  showTicket?: boolean;
  ticketCategory?: string;
  clarifyOptions?: string[];
  imageName?: string;
  queryRef?: string;
};

const LANGUAGES = ["Auto", "English", "தமிழ்", "తెలుగు", "हिन्दी"] as const;
const CAMPUSES = [
  "SIMATS Engineering",
  "SIMATS Deemed University",
  "Saveetha Engineering College (SEC)",
] as const;

const PROMPT_CARDS = [
  {
    key: "admissions",
    title: "Admissions",
    desc: "Eligibility, SIMSAT 2027 & helpline",
    query: "SIMATS Engineering admissions SIMSAT 2027 contact",
    icon: UserCheck,
    accent: "text-light-primary dark:text-dark-primary",
  },
  {
    key: "courses",
    title: "Courses & Academics",
    desc: "18 UG programs & dual degrees",
    query: "programs offered B.Tech CSE AI ML dual degree",
    icon: BookOpen,
    accent: "text-light-primary dark:text-dark-primary",
  },
  {
    key: "hostel",
    title: "Hostel",
    desc: "Housing, facilities & guest house",
    query: "hostel accommodation facilities campus housing",
    icon: Building2,
    accent: "text-light-secondary dark:text-dark-secondary",
  },
  {
    key: "transport",
    title: "Transport",
    desc: "Fleet info & campus access",
    query: "transport vehicles campus infrastructure",
    icon: Bus,
    accent: "text-light-secondary dark:text-dark-secondary",
  },
  {
    key: "library",
    title: "Library",
    desc: "SAIL, SLRC & e-journal access",
    query: "SAIL SLRC library IEEE ProQuest Autolib",
    icon: Library,
    accent: "text-light-primary dark:text-dark-primary",
  },
  {
    key: "placements",
    title: "Placements",
    desc: "Training, recruiters & packages",
    query: "placement cell recruiters salary training",
    icon: Briefcase,
    accent: "text-amber-700 dark:text-amber-300",
  },
] as const;

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function SaveethaBuddyHome() {
  const [dark, setDark] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [language, setLanguage] = useState<(typeof LANGUAGES)[number]>("Auto");
  const [campus, setCampus] = useState<(typeof CAMPUSES)[number]>(CAMPUSES[0]);
  const [input, setInput] = useState("");
  const [health, setHealth] = useState<HealthData | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [activeEvidence, setActiveEvidence] = useState<EvidenceItem | null>(null);
  const [directoryOpen, setDirectoryOpen] = useState(false);
  const [directory, setDirectory] = useState<DirectoryItem[]>([]);
  const [attachedFile, setAttachedFile] = useState<File | null>(null);
  const [feedbackSent, setFeedbackSent] = useState<Record<string, "up" | "down">>({});
  const fileRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") {
        setActiveEvidence(null);
        setDirectoryOpen(false);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    fetch(`${API_BASE}/health`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d: HealthData | null) => setHealth(d))
      .catch(() => setHealth(null));
  }, []);

  async function openDirectory() {
    setDirectoryOpen(true);
    if (directory.length === 0) {
      try {
        const res = await fetch(`${API_BASE}/api/v1/campus/directory`);
        if (res.ok) {
          const data = await res.json();
          setDirectory(data.locations || FALLBACK_DIRECTORY);
          return;
        }
      } catch {
        // fallback below
      }
      setDirectory(FALLBACK_DIRECTORY);
    }
  }

  async function handleSend(rawQuery: string, explicitCategory?: string) {
    const query = rawQuery.trim();
    if (!query || loading) return;
    setLoading(true);
    setInput("");

    let uploadNote = "";
    const fileToSend = attachedFile;
    setAttachedFile(null);

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: "user",
      text: query,
      imageName: fileToSend?.name,
    };
    setMessages((prev) => [...prev, userMsg]);

    try {
      let routeData = classifyLocalIntent(query);
      let results: SearchResult[] = [];
      let usedSnapshot = false;

      if (health?.status === "ok") {
        if (fileToSend) {
          const form = new FormData();
          form.append("text", query);
          form.append("language", language);
          form.append("media", fileToSend);
          const mRes = await fetch(`${API_BASE}/api/v1/multimodal/normalize`, {
            method: "POST",
            body: form,
          });
          if (!mRes.ok) {
            const errBody = await mRes.json().catch(() => ({}));
            uploadNote = `Upload note: ${errBody.detail || "unsupported file"}. `;
          } else {
            uploadNote = `Validated attachment "${fileToSend.name}" (discarded after check). `;
          }
        }

        const routeRes = await fetch(`${API_BASE}/api/v1/agent/route`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query, campus }),
        });
        if (routeRes.ok) {
          routeData = await routeRes.json();
        }

        if (!routeData.needs_clarification) {
          const params = new URLSearchParams({ q: query, limit: "4" });
          if (explicitCategory) params.set("category", explicitCategory);
          const sRes = await fetch(`${API_BASE}/api/v1/sources/search?${params}`);
          if (sRes.ok) {
            const sData = await sRes.json();
            results = sData.results || [];
          }
        }
      } else {
        usedSnapshot = true;
        if (fileToSend) {
          uploadNote = `Attachment "${fileToSend.name}" selected locally (upload validation activates when the FastAPI backend is connected). `;
        }
        if (!routeData.needs_clarification) {
          results = await searchStaticCorpus(query, explicitCategory, 4);
        }
      }

      if (routeData.needs_clarification) {
        setMessages((prev) => [
          ...prev,
          {
            id: `a-${Date.now()}`,
            role: "assistant",
            text: "Could you clarify what you need? Pick one of the options below:",
            clarifyOptions: routeData.clarification_options || [],
            queryRef: query,
          },
        ]);
        return;
      }

      const citations: EvidenceItem[] = results.map((doc, idx) => ({
        index: idx + 1,
        doc_id: doc.doc_id,
        title: doc.title,
        source_url: doc.source_url,
        campus: doc.campus,
        category: doc.category,
        page_number: doc.page_number,
        retrieval_date: doc.retrieval_date,
        excerpt: doc.text.slice(0, 480),
      }));

      const modeTag = usedSnapshot ? " [Public Snapshot]" : "";
      const summaryText =
        results.length > 0
          ? `${uploadNote}I found ${results.length} matching official public source(s) for "${query}".${modeTag} Click any numbered badge below to inspect the verified excerpt and source URL.`
          : `${uploadNote}No matching official public document was found yet for "${query}". Avoid guessing — you can contact the university office or open a support ticket below.`;

      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          text: summaryText,
          citations,
          showTicket: routeData.intent === "support",
          ticketCategory:
            routeData.suggested_category === "hostel"
              ? "Hostel"
              : "General Support",
          queryRef: query,
        },
      ]);
    } catch {
      const fallback = await searchStaticCorpus(query, explicitCategory, 4);
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          text:
            fallback.length > 0
              ? `Found ${fallback.length} matching official public source(s) in the local snapshot for "${query}".`
              : `No matching official public source found yet for "${query}".`,
          citations: fallback.map((doc, idx) => ({
            index: idx + 1,
            doc_id: doc.doc_id,
            title: doc.title,
            source_url: doc.source_url,
            campus: doc.campus,
            category: doc.category,
            page_number: doc.page_number,
            retrieval_date: doc.retrieval_date,
            excerpt: doc.text.slice(0, 480),
          })),
          queryRef: query,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  async function sendFeedback(msg: ChatMessage, rating: "up" | "down") {
    setFeedbackSent((prev) => ({ ...prev, [msg.id]: rating }));
    try {
      await fetch(`${API_BASE}/api/v1/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: msg.queryRef || msg.text,
          rating,
          language,
        }),
      });
    } catch {
      // non-blocking
    }
  }

  return (
    <div className="relative min-h-screen w-full flex overflow-x-hidden">
      {/* Exact Enhanced SIMATS Engineering Backdrop */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <img
          src={
            dark
              ? "/images/simats-campus-dusk.jpg"
              : "/images/simats-campus-day.jpg"
          }
          alt="SIMATS Engineering circular white diamond-lattice building"
          className="w-full h-full object-cover object-[50%_54%] transition-opacity duration-300"
        />
        <div
          className={
            dark
              ? "absolute inset-0 bg-gradient-to-b from-[#031427]/35 via-transparent to-[#031427]/50"
              : "absolute inset-0 bg-gradient-to-b from-sky-900/10 via-transparent to-slate-950/25"
          }
        />
      </div>

      {/* Left Frosted Sidebar */}
      <aside
        className={`${
          sidebarOpen ? "fixed inset-y-0 left-0 flex z-40" : "hidden lg:flex relative z-10"
        } w-[264px] shrink-0 min-h-screen flex-col justify-between p-4 bg-white/85 dark:bg-[#07182B]/85 backdrop-blur-2xl border-r border-white/60 dark:border-white/15 shadow-lg`}
      >
        <div className="flex flex-col gap-4">
          <div className="flex items-center justify-between px-1">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-light-primary dark:bg-dark-primary-container flex items-center justify-center text-white shadow-sm">
                <GraduationCap className="w-5 h-5" />
              </div>
              <span className="font-display text-[21px] font-bold tracking-tight text-light-on-surface dark:text-white leading-none">
                Saveetha Buddy
              </span>
            </div>
            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
              className="lg:hidden p-1.5 rounded-full hover:bg-black/5 dark:hover:bg-white/10"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <button
            type="button"
            onClick={() => {
              setMessages([]);
              setInput("");
              setActiveEvidence(null);
            }}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-light-primary dark:bg-dark-primary-container text-white text-sm font-semibold shadow-sm hover:opacity-95 transition"
          >
            <Plus className="w-4 h-4" />
            <span>New Chat</span>
          </button>

          <label className="relative flex items-center">
            <span className="sr-only">Search campus documents</span>
            <Search className="w-4 h-4 absolute left-3 text-slate-500 dark:text-slate-400 pointer-events-none" />
            <input
              type="search"
              placeholder="Quick search..."
              onKeyDown={(e) => {
                if (e.key === "Enter") handleSend(e.currentTarget.value);
              }}
              className="w-full rounded-xl border border-slate-300/70 dark:border-white/15 bg-white/90 dark:bg-white/10 pl-9 pr-3 py-2 text-sm text-light-on-surface dark:text-white placeholder:text-slate-500 dark:placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </label>

          <div className="rounded-xl bg-light-surface-container-low/80 dark:bg-white/5 border border-slate-200/70 dark:border-white/10 p-3 text-xs space-y-1.5">
            <div className="font-semibold text-slate-700 dark:text-slate-200">
              Live Status
            </div>
            <div className="flex items-center justify-between text-slate-600 dark:text-slate-300">
              <span>Mode</span>
              <span
                className={
                  health?.status === "ok"
                    ? "font-semibold text-emerald-700 dark:text-emerald-300"
                    : "font-semibold text-sky-700 dark:text-sky-300"
                }
              >
                {health?.status === "ok" ? "API Online" : "Public Snapshot"}
              </span>
            </div>
            <div className="flex items-center justify-between text-slate-600 dark:text-slate-300">
              <span>Public Records</span>
              <span className="font-mono font-semibold">
                {health ? health.corpus_documents : 28}
              </span>
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-1.5 pt-4 border-t border-slate-300/50 dark:border-white/15 text-sm font-medium">
          <button
            type="button"
            onClick={openDirectory}
            className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left hover:bg-white/75 dark:hover:bg-white/10 transition"
          >
            <Compass className="w-4 h-4 text-light-secondary dark:text-dark-secondary" />
            <span>Campus Directory</span>
          </button>
          <button
            type="button"
            onClick={() => handleSend("I have a hostel AC maintenance complaint")}
            className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left hover:bg-white/75 dark:hover:bg-white/10 transition"
          >
            <Ticket className="w-4 h-4 text-light-primary dark:text-dark-primary" />
            <span>Raise Support Ticket</span>
          </button>
          <Link
            href="/admin"
            className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg hover:bg-white/75 dark:hover:bg-white/10 transition"
          >
            <ShieldCheck className="w-4 h-4 text-amber-700 dark:text-amber-300" />
            <span>Admin Console</span>
          </Link>

          <div className="flex items-center justify-between px-2.5 py-2 mt-1 rounded-xl bg-white/80 dark:bg-white/5 border border-slate-200/70 dark:border-white/10">
            <span className="text-xs font-medium">Appearance</span>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => setDark(false)}
                aria-pressed={!dark}
                className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium ${
                  !dark
                    ? "bg-light-primary text-white"
                    : "text-slate-400 hover:bg-white/10"
                }`}
              >
                <Sun className="w-3.5 h-3.5" />
                Light
              </button>
              <button
                type="button"
                onClick={() => setDark(true)}
                aria-pressed={dark}
                className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium ${
                  dark
                    ? "bg-dark-primary-container text-white"
                    : "text-slate-600 hover:bg-slate-200/70"
                }`}
              >
                <Moon className="w-3.5 h-3.5" />
                Dark
              </button>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="relative z-10 flex-1 flex flex-col justify-between min-h-screen px-4 sm:px-6 lg:px-8 py-4">
        <header className="flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
              className="lg:hidden w-9 h-9 rounded-full bg-white/90 dark:bg-[#0A1E35]/90 backdrop-blur-xl flex items-center justify-center shadow"
            >
              <Menu className="w-4 h-4" />
            </button>
            <div className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-light-tertiary-container/95 dark:bg-amber-950/90 backdrop-blur-md border border-amber-200/80 dark:border-amber-500/30 shadow-sm">
              <Info className="w-3.5 h-3.5 text-light-tertiary dark:text-amber-300" />
              <span className="text-xs font-medium text-light-on-tertiary-container dark:text-amber-100">
                Independent Prototype — Not an official university service
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <label className="inline-flex items-center gap-1.5 pl-3 pr-2 py-1.5 rounded-full bg-white/90 dark:bg-[#0A1E35]/90 backdrop-blur-xl border border-white/70 dark:border-white/15 shadow-sm">
              <MapPin className="w-3.5 h-3.5 text-light-primary dark:text-dark-primary" />
              <select
                aria-label="Select campus"
                value={campus}
                onChange={(e) =>
                  setCampus(e.target.value as (typeof CAMPUSES)[number])
                }
                className="bg-transparent border-none text-xs font-medium pr-2 focus:outline-none dark:text-white"
              >
                {CAMPUSES.map((c) => (
                  <option key={c} value={c} className="text-slate-900">
                    {c}
                  </option>
                ))}
              </select>
            </label>

            <div
              role="group"
              aria-label="Language selector"
              className="inline-flex items-center gap-0.5 p-1 rounded-full bg-white/90 dark:bg-[#0A1E35]/90 backdrop-blur-xl border border-white/70 dark:border-white/15 shadow-sm"
            >
              {LANGUAGES.map((lang) => (
                <button
                  key={lang}
                  type="button"
                  aria-pressed={language === lang}
                  onClick={() => setLanguage(lang)}
                  className={`px-2.5 py-1 rounded-full text-xs font-medium transition ${
                    language === lang
                      ? "bg-light-primary dark:bg-dark-primary-container text-white"
                      : "text-slate-700 dark:text-slate-200 hover:bg-slate-200/60 dark:hover:bg-white/10"
                  }`}
                >
                  {lang}
                </button>
              ))}
            </div>
          </div>
        </header>

        {/* Center Hero OR Live Conversation */}
        <section className="max-w-4xl w-full mx-auto flex flex-col items-center my-auto py-4">
          {messages.length === 0 ? (
            <div className="w-full max-w-2xl text-center rounded-2xl bg-white/80 dark:bg-[#0A1E35]/85 backdrop-blur-2xl border border-white/70 dark:border-white/15 px-6 sm:px-8 py-5 shadow-lg -mt-12 sm:-mt-20">
              <h1 className="font-display text-3xl sm:text-[42px] leading-[1.08] font-bold tracking-tight text-light-on-surface dark:text-white mb-1.5">
                Your Campus. Your Language. Your Buddy.
              </h1>
              <p className="text-sm sm:text-[15px] text-light-on-surface-variant dark:text-slate-200 max-w-xl mx-auto">
                Ask anything about Saveetha University in English, தமிழ், తెలుగు,
                or हिन्दी — grounded in verified public sources.
              </p>
            </div>
          ) : (
            <div className="w-full space-y-3 max-h-[54vh] overflow-y-auto px-1">
              {messages.map((msg) =>
                msg.role === "user" ? (
                  <div key={msg.id} className="flex justify-end">
                    <div className="max-w-[82%] rounded-2xl rounded-tr-sm bg-light-primary dark:bg-dark-primary-container text-white px-4 py-2.5 shadow-md text-sm">
                      {msg.imageName && (
                        <div className="text-[11px] font-mono bg-white/15 rounded px-2 py-0.5 mb-1.5 inline-block">
                          Attached: {msg.imageName}
                        </div>
                      )}
                      <div>{msg.text}</div>
                    </div>
                  </div>
                ) : (
                  <article
                    key={msg.id}
                    className="rounded-2xl bg-white/95 dark:bg-[#0A1E35]/95 backdrop-blur-2xl border border-white/80 dark:border-white/15 p-4 shadow-lg space-y-3"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-light-secondary dark:text-dark-secondary">
                        Saveetha Buddy · Verified Public Sources
                      </span>
                      <div className="flex items-center gap-1.5">
                        <ReadAloudButton text={msg.text} language={language} />
                        <button
                          type="button"
                          aria-label="Copy response"
                          onClick={() => navigator.clipboard?.writeText(msg.text)}
                          className="w-7 h-7 rounded-full flex items-center justify-center hover:bg-slate-200/70 dark:hover:bg-white/10"
                        >
                          <Copy className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          aria-label="Helpful"
                          onClick={() => sendFeedback(msg, "up")}
                          className={`w-7 h-7 rounded-full flex items-center justify-center ${
                            feedbackSent[msg.id] === "up"
                              ? "bg-emerald-100 text-emerald-700"
                              : "hover:bg-slate-200/70 dark:hover:bg-white/10"
                          }`}
                        >
                          <ThumbsUp className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          aria-label="Not helpful"
                          onClick={() => sendFeedback(msg, "down")}
                          className={`w-7 h-7 rounded-full flex items-center justify-center ${
                            feedbackSent[msg.id] === "down"
                              ? "bg-red-100 text-red-700"
                              : "hover:bg-slate-200/70 dark:hover:bg-white/10"
                          }`}
                        >
                          <ThumbsDown className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>

                    <p className="text-sm text-light-on-surface dark:text-slate-100 leading-relaxed">
                      {msg.text}
                    </p>

                    {msg.clarifyOptions && msg.clarifyOptions.length > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {msg.clarifyOptions.map((opt) => (
                          <button
                            key={opt}
                            type="button"
                            onClick={() => handleSend(opt)}
                            className="px-3 py-1 rounded-full bg-light-surface-container dark:bg-white/10 text-xs font-medium hover:bg-light-primary hover:text-white transition"
                          >
                            {opt}
                          </button>
                        ))}
                      </div>
                    )}

                    {msg.citations && msg.citations.length > 0 && (
                      <div className="flex flex-wrap gap-2 pt-1">
                        {msg.citations.map((cit) => (
                          <button
                            key={cit.doc_id}
                            type="button"
                            onClick={() => setActiveEvidence(cit)}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-light-surface-container-low dark:bg-white/10 border border-slate-200/80 dark:border-white/15 text-xs hover:border-light-primary transition"
                          >
                            <span className="px-1.5 rounded-full bg-light-primary dark:bg-dark-primary-container text-white font-mono text-[10px] font-semibold">
                              [{cit.index}]
                            </span>
                            <span className="max-w-[200px] truncate font-medium">
                              {cit.title}
                            </span>
                          </button>
                        ))}
                      </div>
                    )}

                    {msg.showTicket && (
                      <TicketConfirmationCard
                        defaultSummary={msg.queryRef || "Campus support request"}
                        defaultCategory={msg.ticketCategory || "General Support"}
                        campus={campus}
                      />
                    )}
                  </article>
                )
              )}
              {loading && (
                <div className="text-xs font-medium px-4 py-2 rounded-full bg-white/90 dark:bg-[#0A1E35]/90 inline-block shadow">
                  Checking verified public sources...
                </div>
              )}
            </div>
          )}
        </section>

        {/* Bottom Dock */}
        <footer className="max-w-4xl w-full mx-auto flex flex-col gap-2.5 pb-1">
          {messages.length === 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
              {PROMPT_CARDS.map((card) => {
                const Icon = card.icon;
                return (
                  <button
                    key={card.key}
                    type="button"
                    onClick={() => handleSend(card.query, card.key)}
                    className="text-left flex items-start gap-2.5 rounded-xl bg-white/85 dark:bg-[#0A1E35]/85 backdrop-blur-xl border border-white/75 dark:border-white/15 px-3.5 py-2.5 hover:bg-white dark:hover:bg-[#0F263F] transition shadow-sm"
                  >
                    <Icon className={`w-4 h-4 mt-0.5 shrink-0 ${card.accent}`} />
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-light-on-surface dark:text-white leading-tight">
                        {card.title}
                      </div>
                      <div className="text-xs text-slate-600 dark:text-slate-300 truncate">
                        {card.desc}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          )}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend(input);
            }}
            className="flex flex-col gap-2 rounded-2xl bg-white/90 dark:bg-[#0A1E35]/90 backdrop-blur-2xl border border-white/80 dark:border-white/15 p-3 shadow-xl"
          >
            {attachedFile && (
              <div className="flex items-center justify-between text-xs bg-light-surface-container-low dark:bg-white/10 rounded-lg px-3 py-1.5">
                <span className="font-mono truncate">
                  Attached: {attachedFile.name}
                </span>
                <button
                  type="button"
                  onClick={() => setAttachedFile(null)}
                  className="text-red-600 font-semibold ml-2"
                >
                  Remove
                </button>
              </div>
            )}
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              aria-label="Ask Saveetha Buddy"
              placeholder="Ask about admissions, courses, hostel, library, placements, or report an issue..."
              className="w-full bg-transparent px-1.5 py-1 text-sm sm:text-[15px] text-light-on-surface dark:text-white placeholder:text-slate-500 dark:placeholder:text-slate-400 focus:outline-none"
            />
            <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-200/70 dark:border-white/10">
              <div className="flex flex-wrap items-center gap-1.5 text-xs">
                <input
                  ref={fileRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp,audio/webm,audio/wav,audio/mpeg,audio/ogg,audio/mp4"
                  className="hidden"
                  onChange={(e) => setAttachedFile(e.target.files?.[0] || null)}
                />
                <button
                  type="button"
                  onClick={() => fileRef.current?.click()}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-light-surface-container-low dark:bg-white/10 hover:bg-light-surface-container transition"
                >
                  <ImagePlus className="w-3.5 h-3.5 text-light-primary dark:text-dark-primary" />
                  <span>Attach Media</span>
                </button>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 px-1">
                  Free mode · Live public search + validated uploads
                </span>
              </div>
              <button
                type="submit"
                disabled={loading || !input.trim()}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-light-primary dark:bg-dark-primary-container text-white text-sm font-semibold shadow-sm hover:opacity-95 disabled:opacity-50 transition"
              >
                <span>Ask Buddy</span>
                <ArrowUp className="w-4 h-4" />
              </button>
            </div>
          </form>
        </footer>
      </main>

      <SourceEvidenceDrawer
        item={activeEvidence}
        onClose={() => setActiveEvidence(null)}
      />

      {directoryOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
          onClick={() => setDirectoryOpen(false)}
          role="dialog"
          aria-modal="true"
          aria-label="Verified Campus Directory"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-2xl max-h-[80vh] overflow-y-auto rounded-2xl bg-white dark:bg-[#07182B] border border-slate-200 dark:border-white/15 p-5 shadow-2xl space-y-3"
          >
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-white/15 pb-2.5">
              <h2 className="font-display text-xl font-bold">
                Verified Campus Directory
              </h2>
              <button
                type="button"
                onClick={() => setDirectoryOpen(false)}
                aria-label="Close directory"
                className="p-1.5 rounded-full hover:bg-slate-100 dark:hover:bg-white/10"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Map attribution: OpenStreetMap contributors. Verified coordinates are not invented and await admin confirmation.
            </p>
            <div className="space-y-2.5">
              {directory.map((loc) => (
                <div
                  key={loc.id}
                  className="rounded-xl border border-slate-200 dark:border-white/10 p-3.5 text-xs space-y-1 bg-light-surface-container-low/60 dark:bg-white/5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-semibold text-sm">{loc.name}</span>
                    <span className="px-2 py-0.5 rounded-full bg-blue-100 text-blue-900 dark:bg-blue-900/50 dark:text-blue-200">
                      {loc.institution}
                    </span>
                  </div>
                  <div>{loc.address}</div>
                  {loc.phone && <div>Phone: {loc.phone}</div>}
                  {loc.whatsapp && <div>WhatsApp: {loc.whatsapp}</div>}
                  {loc.email && <div>Email: {loc.email}</div>}
                  {loc.notes && (
                    <div className="text-slate-600 dark:text-slate-300">
                      {loc.notes}
                    </div>
                  )}
                  <a
                    href={loc.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-block font-semibold text-light-primary dark:text-dark-primary hover:underline pt-0.5"
                  >
                    Official Source →
                  </a>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
