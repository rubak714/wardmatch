import { useCallback, useEffect, useState } from "react";
import { addLines, clearLines, decide, getLines, getStatus, type Line, type State, type Status } from "./api";
import { Detail } from "./Detail";
import { productName } from "./text";

const EXAMPLE = `Viggo grün mit Port 150 St
Kompressen 10x10
2x Nitril Handschuhe Größe M
Kanüle grün 0,8x40
Handschuh nitirl large
VVK 19G
DK 16 Latex 10 St
FFP2 Masken 500 St`;

const LABEL: Record<State, string> = {
  waiting: "Reading",
  matched: "Ready to approve",
  open: "Needs you",
  approved: "Approved",
  rejected: "Rejected",
};
const FILTERS: State[] = ["matched", "open", "approved", "rejected"];

export function App() {
  const [lines, setLines] = useState<Line[]>([]);
  const [status, setStatus] = useState<Status | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [filter, setFilter] = useState<State | null>(null);
  const [text, setText] = useState("");
  const [error, setError] = useState("");

  /** Do something on the server, then show what it knows now. */
  const run = useCallback(async (action?: () => Promise<unknown>) => {
    try {
      await action?.();
      setLines(await getLines());
      setError("");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  useEffect(() => {
    run(async () => setStatus(await getStatus()));
  }, [run]);

  const waiting = lines.filter((l) => l.state === "waiting").length;
  useEffect(() => {
    if (!waiting) return;
    const timer = setInterval(run, 1000);
    return () => clearInterval(timer);
  }, [waiting, run]);

  const count = (state: State) => lines.filter((l) => l.state === state).length;
  const shown = lines.filter((l) => !filter || l.state === filter);
  const line = lines.find((l) => l.id === selected) ?? shown.find((l) => l.result);

  const answer = (article: string | null, packs: number | null) =>
    run(async () => {
      if (!line) return;
      await decide(line.id, article, packs);
      const next = shown.find((l) => l.id > line.id && (l.state === "matched" || l.state === "open"));
      setSelected(next?.id ?? line.id);
    });

  return (
    <>
      <header>
        <h1>
          <span aria-hidden>✓</span> WardMatch
        </h1>
        <p>
          {status &&
            `${status.articles} fictional articles · ${status.agent ? "rules and agent" : "rules only, no model found"}`}
        </p>
        {count("approved") > 0 && (
          <a className="button" href="/api/order.csv">
            Download order
          </a>
        )}
      </header>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      <nav aria-label="Filter">
        {FILTERS.map((state) => (
          <button
            key={state}
            className={`tile ${state}`}
            aria-pressed={filter === state}
            onClick={() => setFilter(filter === state ? null : state)}
          >
            <strong>{count(state)}</strong> {LABEL[state]}
          </button>
        ))}
      </nav>

      <main>
        <section className="queue" aria-label="Order lines">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              run(async () => {
                await addLines(text);
                setText("");
              });
            }}
          >
            <label htmlFor="new">Order lines, one per row</label>
            <textarea
              id="new"
              rows={lines.length ? 2 : 8}
              value={text}
              placeholder="Viggo rosa 5 Pack"
              onChange={(e) => setText(e.target.value)}
            />
            <div className="row">
              <button disabled={!text.trim()}>Match</button>
              <button type="button" className="quiet" onClick={() => setText(EXAMPLE)}>
                Insert an example
              </button>
              {lines.length > 0 && (
                <button
                  type="button"
                  className="quiet"
                  onClick={() => confirm("Remove all lines and decisions?") && run(clearLines)}
                >
                  Clear all
                </button>
              )}
            </div>
          </form>
          <ul>
            {shown.map((l) => (
              <li key={l.id}>
                <button aria-current={l.id === line?.id} disabled={!l.result} onClick={() => setSelected(l.id)}>
                  <span className="text">{l.text}</span>
                  <small>{l.result ? productName(l.result.category) : "…"}</small>
                  <span className={`state ${l.state}`}>{LABEL[l.state]}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
        {line?.result ? (
          <Detail key={line.id} line={line} result={line.result} answer={answer} />
        ) : (
          <section className="empty">
            <p>{waiting ? "Reading the first line …" : "Paste some order lines to start."}</p>
          </section>
        )}
      </main>
    </>
  );
}
