import { useState } from "react";
import type { Article, Line, Result } from "./api";
import { cents, euros, mark, productName } from "./text";

type Props = {
  line: Line;
  result: Result;
  answer: (article: string | null, packs: number | null) => void;
};

const TITLE = { match: "Every detail fits", ask: "Please ask the ward", none: "Nobody sells this" };

export function Detail({ line, result, answer }: Props) {
  const articles = result.offers.length ? result.offers : result.closest;
  const [chosen, setChosen] = useState(line.article ?? result.offers[0]?.id ?? null);
  const [packs, setPacks] = useState(String(line.packs ?? result.offers[0]?.packs ?? 1));
  const article = articles.find((a) => a.id === chosen);
  const number = Number(packs);

  const choose = (a: Article) => {
    setChosen(a.id);
    if (a.packs) setPacks(String(a.packs));
  };

  const guess = result.outcome === "match" && result.read_by === "agent";
  const verdict = guess ? "ask" : result.outcome;

  return (
    <section className="detail" aria-label="Selected line">
      <p className="request">
        {mark(line.text, result.details.map((d) => d.quote)).map((piece, i) =>
          piece.marked ? <mark key={i}>{piece.text}</mark> : piece.text,
        )}
      </p>

      <div className={`verdict ${verdict}`}>
        <strong>{guess ? "Please check what the agent has read" : TITLE[result.outcome]}</strong>
        <span>{result.message}</span>
        <span className={`by ${result.read_by}`}>read by {result.read_by === "agent" ? "the agent" : "rules"}</span>
      </div>

      <h2>What the line says</h2>
      <dl>
        <div>
          <dt>product</dt>
          <dd>{productName(result.category)}</dd>
        </div>
        {result.details.map((d) => (
          <div key={d.label}>
            <dt>{d.label}</dt>
            <dd>
              {d.value} <q>{d.quote}</q>
            </dd>
          </div>
        ))}
        {result.quantity && (
          <div>
            <dt>quantity</dt>
            <dd>
              {result.quantity[1]} {result.quantity[0]}
            </dd>
          </div>
        )}
      </dl>
      {result.unused.length > 0 && (
        <p className="unused">
          Words that had no influence: <strong>{result.unused.join(", ")}</strong>
        </p>
      )}

      {result.unusual && (
        <p className="unused">
          <strong>{result.offers[0].packs} packs is a lot.</strong> Please check that no digit is too much.
        </p>
      )}

      <h2>{result.offers.length ? "Fitting articles, cheapest per piece first" : "Similar articles, not a match"}</h2>
      {result.unsaid.length > 0 && (
        <p className="unsaid">The line does not mention: {result.unsaid.join(", ")}. The articles differ there.</p>
      )}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Article</th>
              <th>Check</th>
              <th className="number">Pack</th>
              <th className="number">Per pack</th>
              <th className="number">Per piece</th>
            </tr>
          </thead>
          <tbody>
            {articles.map((a) => (
              <tr key={a.id} className={a.id === chosen ? "chosen" : ""}>
                <td>
                  <label>
                    <input type="radio" name="article" checked={a.id === chosen} onChange={() => choose(a)} />
                    <span>
                      {a.text}
                      <small>
                        {a.supplier} {a.sku}
                        {!a.gtin && " · wrong check digit in the GTIN"}
                      </small>
                    </span>
                  </label>
                </td>
                <td>
                  <Checks article={a} />
                </td>
                <td className="number">{a.pack}</td>
                <td className="number">{euros(a.price)}</td>
                <td className="number">{cents(a.piece_price)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="row decide">
        <label>
          Packs
          <input type="number" min={1} max={10000} value={packs} onChange={(e) => setPacks(e.target.value)} />
        </label>
        <button
          disabled={!article || !Number.isInteger(number) || number < 1}
          onClick={() => article && answer(article.id, number)}
        >
          {article && number > 0 ? `Approve for ${euros(article.price * number)}` : "Choose an article"}
        </button>
        <button className="quiet" onClick={() => answer(null, null)}>
          Reject line
        </button>
      </div>
    </section>
  );
}

function Checks({ article }: { article: Article }) {
  if (!article.same_product) return <span className="check bad">other product</span>;
  return article.checks.map((c) => (
    <span key={c.label} className={`check ${c.ok ? "good" : "bad"}`}>
      {c.ok ? "✓" : "✗"} {c.label} {c.found ?? "not stated"}
    </span>
  ));
}
