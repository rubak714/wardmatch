export type Check = { label: string; wanted: string; found: string | null; ok: boolean };

export type Article = {
  id: string;
  supplier: string;
  sku: string;
  text: string;
  pack: number;
  price: number;
  piece_price: number;
  gtin: string | null;
  packs: number | null;
  same_product: boolean;
  checks: Check[];
};

export type Result = {
  outcome: "match" | "ask" | "none";
  message: string;
  read_by: "rules" | "agent";
  category: string | null;
  quantity: ["packs" | "pieces", number] | null;
  details: { label: string; value: string; quote: string }[];
  unused: string[]; // words of the line that had no influence
  unsaid: string[]; // the fitting articles differ here, and the line does not mention it
  unusual?: boolean; // so many packs that it may be a typing error. Lines from before this check have no answer
  offers: Article[];
  closest: Article[];
};

export type State = "waiting" | "matched" | "open" | "approved" | "rejected";

export type Line = {
  id: number;
  text: string;
  state: State;
  result: Result | null;
  article: string | null;
  packs: number | null;
};

export type Status = { agent: boolean; articles: number };

async function call(path: string, method = "GET", body?: unknown) {
  const response = await fetch(`/api/${path}`, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    const { detail } = await response.json().catch(() => ({ detail: null }));
    throw new Error(typeof detail === "string" ? detail : `The server answered ${response.status}.`);
  }
  return response.status === 204 ? null : response.json();
}

export const getStatus = (): Promise<Status> => call("status");
export const getLines = (): Promise<Line[]> => call("lines");
export const addLines = (text: string) => call("lines", "POST", { text });
export const clearLines = () => call("lines", "DELETE");
export const decide = (line: number, article: string | null, packs: number | null) =>
  call(`lines/${line}/decision`, "POST", { article, packs });
