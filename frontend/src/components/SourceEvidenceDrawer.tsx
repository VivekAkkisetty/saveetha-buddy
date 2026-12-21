"use client";

import { ExternalLink, FileCheck2, X } from "lucide-react";

export type EvidenceItem = {
  index: number;
  doc_id: string;
  title: string;
  source_url: string;
  campus: string;
  category: string;
  page_number: number | null;
  retrieval_date: string;
  excerpt: string;
};

export function SourceEvidenceDrawer({
  item,
  onClose,
}: {
  item: EvidenceItem | null;
  onClose: () => void;
}) {
  if (!item) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-black/30 backdrop-blur-[2px]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Source Evidence Drawer"
    >
      <aside
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-[380px] h-full flex flex-col justify-between bg-white/95 dark:bg-[#07182B]/95 backdrop-blur-2xl border-l border-slate-200/80 dark:border-white/15 p-5 shadow-2xl overflow-y-auto"
      >
        <div className="space-y-4">
          <div className="flex items-center justify-between border-b border-slate-200/70 dark:border-white/15 pb-3">
            <div className="flex items-center gap-2">
              <FileCheck2 className="w-5 h-5 text-light-secondary dark:text-dark-secondary" />
              <h2 className="font-display text-xl font-bold text-light-on-surface dark:text-white">
                Source Evidence [{item.index}]
              </h2>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close evidence drawer"
              className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-slate-200/70 dark:hover:bg-white/10"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="rounded-xl bg-light-surface-container-low/90 dark:bg-white/5 border border-slate-200/70 dark:border-white/10 p-3.5 space-y-3">
            <div>
              <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
                Document Title
              </div>
              <div className="text-sm font-semibold text-light-on-surface dark:text-white">
                {item.title}
              </div>
            </div>
            <div>
              <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
                Official URL
              </div>
              <div
                className="font-mono text-xs text-light-primary dark:text-dark-primary truncate"
                title={item.source_url}
              >
                {item.source_url}
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2 pt-1 text-xs">
              <div>
                <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                  Page
                </span>
                <span className="font-mono font-medium">
                  {item.page_number ?? "Web"}
                </span>
              </div>
              <div>
                <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                  Campus
                </span>
                <span className="font-medium text-light-secondary dark:text-dark-secondary">
                  {item.campus.includes("Engineering") ? "SIMATS Eng." : "SIMATS"}
                </span>
              </div>
              <div>
                <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                  Retrieved
                </span>
                <span className="font-mono">{item.retrieval_date}</span>
              </div>
            </div>
          </div>

          <div className="space-y-1.5">
            <div className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Matched Excerpt
            </div>
            <blockquote className="rounded-xl bg-white dark:bg-white/5 border border-teal-500/25 p-3.5 text-xs leading-relaxed text-slate-700 dark:text-slate-200 whitespace-pre-wrap">
              {item.excerpt}
            </blockquote>
          </div>
        </div>

        <a
          href={item.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-4 w-full inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl bg-light-primary dark:bg-dark-primary-container text-white text-sm font-semibold hover:opacity-95 transition"
        >
          <span>Open Official Source</span>
          <ExternalLink className="w-4 h-4" />
        </a>
      </aside>
    </div>
  );
}
