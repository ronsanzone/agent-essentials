// usage: node check_diagrams.mjs <pele package dir> < diagrams.json
// Parses each Mermaid source with Pele, the renderer the page uses. Prints one line per diagram
// that fails and exits 1, so a bad diagram stops the build instead of showing an error on the page.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const { render } = await import(pathToFileURL(join(process.argv[2], "dist/pele.js")).href);
const diagrams = JSON.parse(readFileSync(0, "utf8"));
let failed = 0;
for (const [label, text] of diagrams) {
  try {
    render(text);
  } catch (e) {
    failed++;
    console.log(`${label}: ${String(e.message).split("\n").slice(0, 2).join(" | ")}`);
  }
}
process.exit(failed ? 1 : 0);
