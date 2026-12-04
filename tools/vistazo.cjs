const { chromium } = require(process.env.PW_CORE);
(async () => {
  const b = await chromium.launch({ channel: "msedge" });
  const p = await b.newPage({ viewport: { width: 1366, height: 900 } });
  const err = []; p.on("console", m => m.type()==="error" && err.push(m.text()));
  await p.goto("http://127.0.0.1:3012/");
  await p.getByText("Consultando SWAPI…").waitFor({ state: "detached", timeout: 60000 });
  await p.waitForTimeout(600);
  await p.screenshot({ path: process.argv[2] });
  console.log(await p.locator(".archivo-resumen").innerText(), "| tarjetas:", await p.locator(".archivo-tarjeta").count(), "| errores:", err);
  await b.close();
})();
