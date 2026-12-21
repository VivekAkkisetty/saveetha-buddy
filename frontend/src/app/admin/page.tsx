"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ExternalLink,
  GraduationCap,
  Info,
  ShieldCheck,
} from "lucide-react";
import { loadStaticCorpus } from "@/lib/publicData";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

type AdminDoc = {
  doc_id: string;
  title: string;
  campus: string;
  category: string;
  source_url: string;
  page_number: number | null;
  retrieval_date: string;
  hash_short: string;
  content_type: string;
};

type AdminAnalytics = {
  corpus: {
    total_records: number;
    by_category: Record<string, number>;
    by_campus: Record<string, number>;
  };
  documents: AdminDoc[];
  activity: {
    tickets_total: number;
    feedback_up: number;
    feedback_down: number;
    unanswered_count: number;
    unanswered_recent: Array<{ id: number; query: string; language: string; created_at: string }>;
    audit_recent: Array<{ actor: string; action: string; target: string; created_at: string }>;
  };
};

export default function AdminConsolePage() {
  const [data, setData] = useState<AdminAnalytics | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/v1/admin/analytics`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d: AdminAnalytics) => setData(d))
      .catch(async () => {
        const docs = await loadStaticCorpus();
        if (docs.length === 0) {
          setErr("Could not load corpus snapshot.");
          return;
        }
        const by_category: Record<string, number> = {};
        const by_campus: Record<string, number> = {};
        for (const d of docs) {
          by_category[d.category] = (by_category[d.category] || 0) + 1;
          by_campus[d.campus] = (by_campus[d.campus] || 0) + 1;
        }
        setData({
          corpus: {
            total_records: docs.length,
            by_category,
            by_campus,
          },
          documents: docs,
          activity: {
            tickets_total: 0,
            feedback_up: 0,
            feedback_down: 0,
            unanswered_count: 0,
            unanswered_recent: [],
            audit_recent: [],
          },
        });
      });
  }, []);

  const maxCat = data
    ? Math.max(1, ...Object.values(data.corpus.by_category))
    : 1;

  return (
    <div className="relative min-h-screen w-full flex overflow-x-hidden">
      {/* Same Enhanced Daylight SIMATS Engineering Campus Backdrop */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <img
          src="/images/simats-campus-day.jpg"
          alt="SIMATS Engineering circular white diamond-lattice building"
          className="w-full h-full object-cover object-[50%_54%]"
        />
        <div className="absolute inset-0 bg-gradient-to-b from-white/25 via-transparent to-slate-950/25" />
      </div>

      <aside className="hidden md:flex relative z-10 w-[248px] shrink-0 min-h-screen flex-col justify-between bg-white/85 backdrop-blur-2xl border-r border-white/70 p-4 shadow-lg">
        <div className="space-y-4">
          <div className="flex items-center gap-2.5 px-1">
            <div className="w-9 h-9 rounded-xl bg-light-primary flex items-center justify-center text-white shadow-sm">
              <GraduationCap className="w-5 h-5" />
            </div>
            <span className="font-display text-[21px] font-bold tracking-tight text-light-on-surface leading-none">
              Saveetha Buddy
            </span>
          </div>
          <div className="px-3 py-2 rounded-xl bg-light-primary text-white text-sm font-semibold">
            Knowledge &amp; Analytics
          </div>
        </div>
        <Link
          href="/"
          className="inline-flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-medium text-light-on-surface hover:bg-white/80 border border-slate-200/70"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Student Chat
        </Link>
      </aside>

      <main className="relative z-10 flex-1 p-5 sm:p-6 space-y-4 max-w-6xl">
        <header className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="font-display text-2xl sm:text-[28px] font-bold text-light-on-surface bg-white/90 backdrop-blur-xl px-4 py-1.5 rounded-xl border border-white/80 shadow-sm">
              Admin Knowledge &amp; Analytics
            </h1>
            <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-red-100 text-red-900 border border-red-200 text-xs font-semibold">
              <ShieldCheck className="w-3.5 h-3.5" />
              Prototype Local View (Auth via Supabase in prod)
            </span>
          </div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-light-tertiary-container/95 border border-amber-200/80 text-xs font-medium text-light-on-tertiary-container">
            <Info className="w-3.5 h-3.5 text-light-tertiary" />
            Real aggregate records only — zero fabricated metrics
          </div>
        </header>

        {err && (
          <div className="rounded-xl bg-amber-50/95 border border-amber-300 p-4 text-sm text-amber-900">
            {err}
          </div>
        )}

        {data && (
          <>
            <section className="grid grid-cols-2 lg:grid-cols-4 gap-3">
              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm">
                <div className="text-xs text-slate-600">Collected Records</div>
                <div className="font-display text-3xl font-bold text-light-on-surface tabular-nums">
                  {data.corpus.total_records}
                </div>
              </div>
              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm">
                <div className="text-xs text-slate-600">Support Tickets</div>
                <div className="font-display text-3xl font-bold text-light-primary tabular-nums">
                  {data.activity.tickets_total}
                </div>
              </div>
              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm">
                <div className="text-xs text-slate-600">Feedback (Up / Down)</div>
                <div className="font-display text-3xl font-bold text-light-secondary tabular-nums">
                  {data.activity.feedback_up} / {data.activity.feedback_down}
                </div>
              </div>
              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm">
                <div className="text-xs text-slate-600">Unanswered Logged</div>
                <div className="font-display text-3xl font-bold text-amber-700 tabular-nums">
                  {data.activity.unanswered_count}
                </div>
              </div>
            </section>

            <section className="grid lg:grid-cols-2 gap-3.5">
              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm space-y-2.5">
                <h2 className="text-sm font-semibold text-light-on-surface">
                  Records by Category (Live Corpus)
                </h2>
                <div className="space-y-1.5">
                  {Object.entries(data.corpus.by_category).map(([cat, cnt]) => (
                    <div key={cat} className="flex items-center gap-2 text-xs">
                      <span className="w-24 capitalize text-slate-700">{cat}</span>
                      <div className="flex-1 h-2.5 rounded-full bg-slate-200 overflow-hidden">
                        <div
                          className="h-full bg-light-primary rounded-full"
                          style={{ width: `${Math.round((cnt / maxCat) * 100)}%` }}
                        />
                      </div>
                      <span className="font-mono w-6 text-right">{cnt}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-xl bg-white/90 backdrop-blur-2xl border border-white/80 p-4 shadow-sm space-y-2">
                <h2 className="text-sm font-semibold text-light-on-surface">
                  Recent Audit Log
                </h2>
                {data.activity.audit_recent.length === 0 ? (
                  <p className="text-xs text-slate-500">
                    No ticket/admin actions logged yet.
                  </p>
                ) : (
                  <ul className="space-y-1.5 font-mono text-[11px] text-slate-700">
                    {data.activity.audit_recent.map((a, i) => (
                      <li key={i} className="truncate">
                        {a.created_at.slice(0, 19)} · {a.actor} · {a.action} ·{" "}
                        {a.target}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </section>

            <section className="rounded-xl bg-white/95 backdrop-blur-2xl border border-white/80 overflow-hidden shadow-md">
              <div className="flex items-center justify-between px-4 py-3 border-b border-slate-200/70">
                <h2 className="text-sm font-semibold text-light-on-surface">
                  Public Source Corpus ({data.documents.length} deduplicated records)
                </h2>
                <Link href="/" className="text-xs font-semibold text-light-primary hover:underline md:hidden">
                  Back to Chat
                </Link>
              </div>
              <div className="overflow-x-auto max-h-[380px] overflow-y-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead className="sticky top-0 bg-light-surface-container-low text-slate-600">
                    <tr>
                      <th className="px-4 py-2 font-semibold">Title</th>
                      <th className="px-4 py-2 font-semibold">Campus</th>
                      <th className="px-4 py-2 font-semibold">Category</th>
                      <th className="px-4 py-2 font-semibold">SHA-256</th>
                      <th className="px-4 py-2 font-semibold">Source</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200/60">
                    {data.documents.map((doc) => (
                      <tr key={doc.doc_id} className="hover:bg-slate-50/70">
                        <td className="px-4 py-2 font-medium text-light-on-surface">
                          {doc.title}
                          {doc.page_number ? ` (p. ${doc.page_number})` : ""}
                        </td>
                        <td className="px-4 py-2 text-slate-600">{doc.campus}</td>
                        <td className="px-4 py-2 capitalize text-slate-600">
                          {doc.category}
                        </td>
                        <td className="px-4 py-2 font-mono text-slate-500">
                          {doc.hash_short}…
                        </td>
                        <td className="px-4 py-2">
                          <a
                            href={doc.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 font-semibold text-light-primary hover:underline"
                          >
                            Open
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}
