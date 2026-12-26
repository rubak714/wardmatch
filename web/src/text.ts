/** Cut a line into pieces, so that the quotes that prove a detail can be marked. */
export function mark(text: string, quotes: string[]): { text: string; marked: boolean }[] {
  const marked = new Array<boolean>(text.length).fill(false);
  for (const quote of quotes) {
    const start = text.toLowerCase().indexOf(quote.toLowerCase());
    if (quote && start >= 0) marked.fill(true, start, start + quote.length);
  }
  const pieces: { text: string; marked: boolean }[] = [];
  for (let i = 0; i < text.length; i++) {
    const last = pieces.at(-1);
    if (last && last.marked === marked[i]) last.text += text[i];
    else pieces.push({ text: text[i], marked: marked[i] });
  }
  return pieces;
}

const NAMES: Record<string, string> = {
  exam_glove: "Examination gloves",
  surgical_glove: "Surgical gloves",
  iv_cannula: "IV cannula",
  needle: "Needle",
  syringe: "Syringe",
  gauze: "Gauze",
  foley_catheter: "Bladder catheter",
  suction_catheter: "Suction catheter",
  dressing: "Wound dressing",
  infusion_set: "Infusion set",
  extension_line: "Extension line",
  bandage: "Bandage",
  mask: "Mask",
  hand_sanitizer: "Hand disinfectant",
  blood_tube: "Blood tube",
};
export const productName = (category: string | null) =>
  category ? (NAMES[category] ?? category) : "Not recognised";

const money = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" });
export const euros = (value: number) => money.format(value);
export const cents = (value: number) => `${(value * 100).toFixed(1)} ct`;
