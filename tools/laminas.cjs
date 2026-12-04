// Fotografía cada lámina HTML de qa/laminas en entregables/capturas (escala 2, sin puntero).
const { chromium } = require(process.env.PW_CORE);
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const raiz = path.join(__dirname, "..");
(async () => {
  const b = await chromium.launch({ channel: "msedge" });
  try {
    const page = await b.newPage({ viewport: { width: 1040, height: 1200 }, deviceScaleFactor: 2 });
    for (const f of fs.readdirSync(path.join(raiz, "qa/laminas"))) {
      await page.goto(pathToFileURL(path.join(raiz, "qa/laminas", f)).href);
      await page.locator("article").screenshot({ path: path.join(raiz, "entregables/capturas", f.replace(".html", ".png")) });
    }
    console.log("fotografiadas", fs.readdirSync(path.join(raiz, "qa/laminas")).length);
  } finally { await b.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
