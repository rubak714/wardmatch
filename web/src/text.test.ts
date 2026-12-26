import { expect, test } from "vitest";
import { mark } from "./text";

test("the quotes are marked, the rest is not", () => {
  expect(mark("Viggo grün mit Port", ["grün", "Port"])).toEqual([
    { text: "Viggo ", marked: false },
    { text: "grün", marked: true },
    { text: " mit ", marked: false },
    { text: "Port", marked: true },
  ]);
});

test("nothing gets lost, whatever is quoted", () => {
  const text = "<b>10x10</b> steril";
  const pieces = mark(text, ["10x10", "", "not there", "x10"]);
  expect(pieces.map((p) => p.text).join("")).toBe(text);
});
