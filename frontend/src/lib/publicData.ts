export type PublicDoc = {
  doc_id: string;
  source_url: string;
  title: string;
  campus: string;
  category: string;
  page_number: number | null;
  retrieval_date: string;
  hash_short: string;
  content_type: string;
  text: string;
};

let cachedDocs: PublicDoc[] | null = null;

export const FALLBACK_DIRECTORY = [
  {
    id: "simats-eng-main",
    name: "SIMATS Engineering (Saveetha School of Engineering)",
    institution: "SIMATS Engineering",
    address: "Saveetha Nagar, Thandalam, Chennai - 602 105, Tamil Nadu, India",
    phone: "1800 123 746287 / 8939994247",
    whatsapp: "7092180202",
    email: "admissions.simats@saveetha.com",
    source_url: "https://simatsengineering.com/contact-us",
  },
  {
    id: "simats-placements",
    name: "Centre for Career Development (Placements)",
    institution: "SIMATS Engineering",
    address: "Saveetha Nagar, Thandalam, Chennai - 602 105",
    phone: "89399 77042",
    email: "placement@simats.com / placement.sse@saveetha.com",
    source_url: "https://simatsengineering.com/placement",
  },
  {
    id: "simats-sail-library",
    name: "SAIL Central Library (Saveetha Academic Infotech Library)",
    institution: "SIMATS Deemed University",
    address: "Saveetha Nagar, Thandalam, Chennai - 602 105",
    notes:
      "Inaugurated 2020; digital library with 200 internet-connected systems; Autolib 5.0 & Librarika ILS.",
    source_url: "https://www.saveetha.com/integrated-library-management-system",
  },
  {
    id: "simats-slrc-library",
    name: "Saveetha Learning Resource Center (SLRC)",
    institution: "SIMATS Engineering",
    address: "Saveetha School of Engineering building, Thandalam, Chennai - 602 105",
    notes:
      "Central engineering library (34,000 books, 40 computer systems reported on official ILMS page).",
    source_url: "https://www.saveetha.com/integrated-library-management-system",
  },
  {
    id: "simats-clarification",
    name: "General / NIRF Clarification Office",
    institution: "SIMATS Deemed University",
    address: "Saveetha Nagar, Thandalam, Kanchipuram - Chennai Rd, Chennai 602105",
    email: "clarification@saveetha.com",
    source_url: "https://www.saveetha.com/",
  },
];

export async function loadStaticCorpus(): Promise<PublicDoc[]> {
  if (cachedDocs) return cachedDocs;
  const res = await fetch("/data/corpus.json");
  if (!res.ok) return [];
  cachedDocs = (await res.json()) as PublicDoc[];
  return cachedDocs;
}

export async function searchStaticCorpus(
  query: string,
  category?: string,
  limit = 4
): Promise<PublicDoc[]> {
  const docs = await loadStaticCorpus();
  const terms = query
    .toLowerCase()
    .split(/[^a-z0-9\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]+/)
    .filter((t) => t.length > 1);

  const scored = docs
    .filter((d) => !category || d.category.toLowerCase() === category.toLowerCase())
    .map((doc) => {
      const hay = `${doc.title} ${doc.category} ${doc.campus} ${doc.text}`.toLowerCase();
      const titleHay = `${doc.title} ${doc.category} ${doc.campus}`.toLowerCase();
      let score = 0;
      for (const term of terms) {
        if (titleHay.includes(term)) score += 3;
        if (hay.includes(term)) score += 1;
      }
      return { doc, score };
    })
    .filter((item) => terms.length === 0 || item.score > 0)
    .sort((a, b) => b.score - a.score);

  return scored.slice(0, limit).map((item) => item.doc);
}

export function classifyLocalIntent(query: string): {
  intent: string;
  needs_clarification: boolean;
  clarification_options: string[];
  suggested_category?: string;
} {
  const q = query.trim().toLowerCase();
  if (q.length < 4) {
    return {
      intent: "clarify",
      needs_clarification: true,
      clarification_options: [
        "Admissions & SIMSAT 2027",
        "Engineering Courses & Departments",
        "SAIL & SLRC Library",
        "Placements & Contacts",
        "Raise a Support Ticket",
      ],
    };
  }
  if (/complaint|broken|repair|ticket|issue|ac |wifi|maintenance|grievance/.test(q)) {
    return {
      intent: "support",
      needs_clarification: false,
      clarification_options: [],
      suggested_category: q.includes("hostel") || q.includes("ac") ? "hostel" : "contacts",
    };
  }
  return {
    intent: "knowledge",
    needs_clarification: false,
    clarification_options: [],
  };
}
