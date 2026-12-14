import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import katex from "../web/node_modules/katex/dist/katex.mjs";
import { createHighlighter } from "../web/node_modules/shiki/dist/index.mjs";
import { renderNotes } from "./render-notes.mjs";
import { cdlAsset, synchronizeCodeAssets } from "./code-assets.mjs";
const root = new URL("../", import.meta.url);
const assetDirectory = new URL(
  "../web/public/implementation-code/",
  import.meta.url,
);
const assets = new Map();
const directory = new URL("../web/src/data/generated/", import.meta.url);
const axon = {
  name: "axon",
  scopeName: "source.axon",
  patterns: [
    { name: "comment.line.double-slash", match: "//.*$" },
    {
      name: "keyword.control",
      match: "\\b(if|else|do|end|return|throw|try|catch|and|or|not|def)\\b",
    },
    { name: "constant.language", match: "\\b(true|false|null)\\b" },
    { name: "constant.numeric", match: "\\b[0-9]+(?:\\.[0-9]+)?\\b" },
    {
      name: "string.quoted.double",
      begin: '"',
      end: '"',
      patterns: [{ name: "constant.character.escape", match: "\\\\." }],
    },
  ],
};
const modelica = {
  name: "modelica",
  scopeName: "source.modelica",
  patterns: [
    { name: "comment.line.double-slash", match: "//.*$" },
    {
      name: "keyword.control",
      match:
        "\\b(model|block|equation|algorithm|end|connect|parameter|input|output|if|then|else|when|annotation|extends)\\b",
    },
    { name: "storage.type", match: "\\b(Real|Integer|Boolean|String)\\b" },
    { name: "constant.numeric", match: "\\b[0-9]+(?:\\.[0-9]+)?\\b" },
    { name: "string.quoted.double", begin: '"', end: '"' },
  ],
};
const highlighter = await createHighlighter({
  themes: ["github-dark", "github-light"],
  langs: ["python", "rust", "sql", "r", "json", axon, modelica],
});
const check = process.argv.includes("--check");
for (const name of readdirSync(directory).filter((name) =>
  name.startsWith("rule-"),
)) {
  const url = new URL(name, directory);
  const data = JSON.parse(readFileSync(url, "utf8"));
  data.mathHtml = katex.renderToString(data.math.latex, {
    throwOnError: true,
    output: "htmlAndMathml",
    trust: false,
  });
  if (data.figureData.logic?.eligibility)
    data.eligibilityMathHtml = katex.renderToString(
      data.figureData.logic.eligibility.latex,
      { throwOnError: true, output: "htmlAndMathml", trust: false },
    );
  data.symbolHtml = Object.fromEntries(
    data.math.symbols.map((symbol) => [
      symbol.symbol,
      katex.renderToString(symbol.symbol, {
        throwOnError: true,
        output: "htmlAndMathml",
        trust: false,
      }),
    ]),
  );
  const notesUrl = new URL(
    data.notesSourcePath,
    "https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/",
  );
  data.notesHtml = renderNotes(data.notes, notesUrl.href);
  data.codeHtml = {};
  data.codeAssets = {};
  delete data.code.cdl;
  const cdlPath = data.implementations.cdl?.path;
  if (cdlPath) {
    const source = readFileSync(new URL(cdlPath, root), "utf8");
    const asset = cdlAsset(cdlPath, source, highlighter);
    data.codeAssets.cdl = asset.reference;
    assets.set(asset.reference.sha256 + ".json", asset.encoded);
  }
  for (const [language, code] of Object.entries(data.code)) {
    data.codeHtml[language] = highlighter.codeToHtml(code, {
      lang: language,
      themes: { light: "github-light", dark: "github-dark" },
    });
  }
  data.presentationDigest = createHash("sha256")
    .update(
      JSON.stringify({
        math: data.math,
        code: data.code,
        codeAssets: data.codeAssets,
      }),
    )
    .digest("hex");
  const output = JSON.stringify(data, null, 2) + "\n";
  if (check && readFileSync(url, "utf8") !== output)
    throw new Error(`Stale presentation: ${name}`);
  if (!check) writeFileSync(url, output);
}
synchronizeCodeAssets(assetDirectory, assets, check);
highlighter.dispose();
