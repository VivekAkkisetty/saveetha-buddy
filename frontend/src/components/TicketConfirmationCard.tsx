"use client";

import { useState } from "react";
import { CheckCircle2, Ticket } from "lucide-react";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export function TicketConfirmationCard({
  defaultSummary,
  defaultCategory,
  campus,
  onCreated,
}: {
  defaultSummary: string;
  defaultCategory: string;
  campus: string;
  onCreated?: (ticketId: string) => void;
}) {
  const [summary, setSummary] = useState(defaultSummary);
  const [category, setCategory] = useState(defaultCategory);
  const [editing, setEditing] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [createdId, setCreatedId] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function confirmCreate() {
    setSubmitting(true);
    setErr(null);
    try {
      const res = await fetch(`${API_BASE}/api/v1/tickets`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          summary,
          category,
          department: "Demo Department",
          campus,
          confirmed: true,
        }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `HTTP ${res.status}`);
      }
      const data = await res.json();
      setCreatedId(data.ticket_id);
      onCreated?.(data.ticket_id);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Could not create ticket.");
    } finally {
      setSubmitting(false);
    }
  }

  if (createdId) {
    return (
      <div className="rounded-xl bg-emerald-50/95 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-500/40 p-3.5 flex items-center gap-2.5 text-sm">
        <CheckCircle2 className="w-5 h-5 text-emerald-600 dark:text-emerald-300 shrink-0" />
        <div>
          <span className="font-semibold text-emerald-900 dark:text-emerald-100">
            Support ticket created:
          </span>{" "}
          <span className="font-mono font-bold text-emerald-800 dark:text-emerald-200">
            {createdId}
          </span>{" "}
          <span className="text-xs text-emerald-700 dark:text-emerald-300">
            (Demo Department · Stored locally in prototype helpdesk)
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-xl bg-white/95 dark:bg-[#0F263F]/95 border border-amber-300/70 dark:border-amber-500/30 p-4 shadow-md space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Ticket className="w-4 h-4 text-amber-700 dark:text-amber-300" />
          <h3 className="font-semibold text-sm text-light-on-surface dark:text-white">
            Support Ticket Confirmation
          </h3>
        </div>
        <span className="px-2.5 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950 text-amber-900 dark:text-amber-200 border border-amber-300/60 dark:border-amber-500/30 text-[11px] font-medium">
          Demo Department
        </span>
      </div>

      {editing ? (
        <div className="grid sm:grid-cols-2 gap-2.5">
          <label className="text-xs space-y-1">
            <span className="text-slate-500 dark:text-slate-400">Summary</span>
            <input
              value={summary}
              onChange={(e) => setSummary(e.target.value)}
              className="w-full rounded-lg border border-slate-300 dark:border-white/20 bg-white dark:bg-white/10 px-2.5 py-1.5 text-xs"
            />
          </label>
          <label className="text-xs space-y-1">
            <span className="text-slate-500 dark:text-slate-400">Category</span>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-full rounded-lg border border-slate-300 dark:border-white/20 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs"
            >
              <option value="Hostel">Hostel</option>
              <option value="Transport">Transport</option>
              <option value="Admissions">Admissions</option>
              <option value="Academics">Academics</option>
              <option value="General Support">General Support</option>
            </select>
          </label>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 gap-2 text-xs">
          <div>
            <span className="block text-slate-500 dark:text-slate-400">
              Issue Summary
            </span>
            <span className="font-medium text-light-on-surface dark:text-white">
              {summary}
            </span>
          </div>
          <div>
            <span className="block text-slate-500 dark:text-slate-400">
              Category
            </span>
            <span className="font-medium text-light-on-surface dark:text-white">
              {category}
            </span>
          </div>
        </div>
      )}

      {err && <p className="text-xs text-red-600 dark:text-red-300">{err}</p>}

      <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
        <span className="text-[11px] text-slate-500 dark:text-slate-400">
          Review before creating — tickets are never auto-submitted.
        </span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setEditing((v) => !v)}
            className="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-white/20 text-xs font-medium hover:bg-slate-100 dark:hover:bg-white/10"
          >
            {editing ? "Done Editing" : "Edit Details"}
          </button>
          <button
            type="button"
            disabled={submitting || summary.trim().length < 5}
            onClick={confirmCreate}
            className="px-3.5 py-1.5 rounded-lg bg-light-primary dark:bg-dark-primary-container text-white text-xs font-semibold hover:opacity-95 disabled:opacity-50"
          >
            {submitting ? "Creating..." : "Confirm & Create Ticket"}
          </button>
        </div>
      </div>
    </div>
  );
}
