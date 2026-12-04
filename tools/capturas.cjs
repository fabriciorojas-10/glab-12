// Capturas reales de la aplicación en ejecución (Edge sin interfaz, sin puntero de mouse).
// Uso: node tools/capturas.cjs <escena>   Las imágenes van a entregables/capturas.
const { chromium } = require(process.env.PW_CORE);
const fs = require("node:fs");
const path = require("node:path");
const raiz = path.join(__dirname, "..");
const salida = (n) => path.join(raiz, "entregables", "capturas", n + ".png");
const APP = "http://127.0.0.1:3012/";

async function foto(page, nombre, clip) {
  await page.mouse.move(0, 0);
  await page.waitForTimeout(300);
  await page.screenshot({ path: salida(nombre), clip, fullPage: !clip });
  console.log("captura", nombre);
}

// Recorta al contenido de #root (más un margen) para las pantallas sencillas de la guía.
async function contenido(page, nombre, ancho = 1366) {
  const alto = await page.evaluate(() => Math.ceil(document.querySelector("#root").getBoundingClientRect().bottom));
  await foto(page, nombre, { x: 0, y: 0, width: ancho, height: Math.min(alto + 16, 1400) });
}

const esperarSwapi = (page) => page.waitForResponse((r) => r.url().includes("swapi.dev/api/people"), { timeout: 30000 });

const escenas = {
  async "paso5"(page, etiqueta) {
    const r = esperarSwapi(page);
    await page.goto(APP);
    await r;
    await page.waitForTimeout(800);
    await contenido(page, `p05-characterlist-${etiqueta}`);
  },
  async "paso8"(page) {
    await page.goto(APP, { waitUntil: "networkidle" });
    await contenido(page, "p08-dataloader-inicial");
    await page.getByRole("button", { name: "Cargar Datos" }).click();
    await contenido(page, "p08-dataloader-cargando");
    await page.getByText("Elemento 3").waitFor();
    await contenido(page, "p08-dataloader-datos");
  },
  async "paso10"(page) {
    await page.goto(APP, { waitUntil: "networkidle" });
    await contenido(page, "p10-characterloader-inicial");
    const r = esperarSwapi(page);
    await page.getByRole("button", { name: "Cargar Personajes" }).click();
    await contenido(page, "p10-characterloader-cargando");
    await r;
    await page.getByText("Luke Skywalker").waitFor();
    await page.waitForTimeout(400);
    await contenido(page, "p10-characterloader-datos");
  },
};

// Escenas de la tarea: registran las peticiones a SWAPI para documentar el comportamiento Ajax.
const peticiones = [];
async function listo(page) {
  await page.getByText("Consultando SWAPI…").waitFor({ state: "detached", timeout: 60000 });
  await page.waitForTimeout(500);
}
async function escribir(page, texto) {
  await page.locator("#buscar").pressSequentially(texto, { delay: 120 });
}

Object.assign(escenas, {
  async "tarea"(page) {
    page.on("request", (r) => r.url().includes("swapi.dev") && peticiones.push({ t: Date.now(), url: r.url(), estado: "enviada" }));
    page.on("requestfailed", (r) => r.url().includes("swapi.dev") && peticiones.push({ t: Date.now(), url: r.url(), estado: "cancelada: " + r.failure().errorText }));
    page.on("requestfinished", async (r) => {
      if (!r.url().includes("swapi.dev")) return;
      const resp = await r.response();
      peticiones.push({ t: Date.now(), url: r.url(), estado: "HTTP " + (resp ? resp.status() : "?") });
    });

    await page.goto(APP);
    await listo(page);
    await foto(page, "t01-inicio", { x: 0, y: 0, width: 1366, height: 900 });

    // Todos los resultados: se desplaza al final para mostrar que no son solo 10.
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(500);
    await foto(page, "t02-final-de-la-lista", { x: 0, y: 0, width: 1366, height: 900 });
    await page.evaluate(() => window.scrollTo(0, 0));

    peticiones.length = 0;
    const marca = Date.now();
    await escribir(page, "sky");
    // Se toma enseguida (sin la pausa de foto): la espera de 350 ms aún no termina y se ve el estado de carga.
    await page.screenshot({ path: salida("t03-escribiendo"), clip: { x: 0, y: 0, width: 1366, height: 520 } });
    console.log("captura t03-escribiendo");
    await listo(page);
    await foto(page, "t04-busqueda-sky", { x: 0, y: 0, width: 1366, height: 760 });
    fs.writeFileSync(path.join(raiz, "evidencias", "peticiones-sky.json"), JSON.stringify(peticiones.map((p) => ({ ...p, ms: p.t - marca })), null, 2));

    await page.locator("#buscar").fill("");
    await escribir(page, "dar");
    await listo(page);
    await foto(page, "t05-busqueda-dar", { x: 0, y: 0, width: 1366, height: 760 });

    await page.locator("#buscar").fill("");
    await escribir(page, "a");
    await listo(page);
    await foto(page, "t06-busqueda-a", { x: 0, y: 0, width: 1366, height: 900 });

    await page.locator("#filtro-genero").selectOption("female");
    await page.waitForTimeout(300);
    await foto(page, "t07-filtro-genero", { x: 0, y: 0, width: 1366, height: 900 });
    await page.locator("#filtro-peso").selectOption("ligero");
    await page.waitForTimeout(300);
    await foto(page, "t08-filtro-genero-peso", { x: 0, y: 0, width: 1366, height: 760 });

    await page.getByRole("button", { name: "Quitar filtros" }).click();
    await page.locator("#filtro-altura").selectOption("alta");
    await page.locator("#filtro-orden").selectOption("za");
    await page.waitForTimeout(300);
    await foto(page, "t09-altura-za", { x: 0, y: 0, width: 1366, height: 900 });

    await page.getByRole("button", { name: "Quitar filtros" }).click();
    await page.locator("#buscar").fill("");
    await escribir(page, "yoda2");
    await listo(page);
    await foto(page, "t10-sin-coincidencias", { x: 0, y: 0, width: 1366, height: 640 });
  },
  async "tarea-error"(page) {
    // Simula una caída de la red solo en esta prueba para ver el mensaje de error y el botón Reintentar.
    let bloquear = true;
    await page.route("**/swapi.dev/**", (route) => (bloquear ? route.abort("internetdisconnected") : route.continue()));
    await page.goto(APP);
    await page.getByText("No se pudo conectar con SWAPI").waitFor({ timeout: 30000 });
    await foto(page, "t11-error-red", { x: 0, y: 0, width: 1366, height: 560 });
    bloquear = false;
    await page.getByRole("button", { name: "Reintentar" }).click();
    await listo(page);
    await foto(page, "t12-reintento-ok", { x: 0, y: 0, width: 1366, height: 560 });
  },
  async "tarea-movil"(page) {
    await page.goto(APP);
    await listo(page);
    await escribir(page, "lu");
    await listo(page);
    await foto(page, "t13-movil");
  },
});

(async () => {
  const [escena, etiqueta] = process.argv.slice(2);
  const b = await chromium.launch({ channel: "msedge" });
  const page = await b.newPage({
    viewport: { width: Number(process.env.ANCHO || 1366), height: Number(process.env.ALTO || 900) },
    deviceScaleFactor: Number(process.env.ESCALA || 1.5),
    locale: "es-PE",
    timezoneId: "America/Lima",
  });
  const errores = [];
  page.on("console", (m) => m.type() === "error" && errores.push(m.text().slice(0, 160)));
  try {
    await escenas[escena](page, etiqueta);
  } finally {
    await b.close();
  }
  console.log(escena, "listo | errores de consola:", errores.length ? errores : "ninguno");
})().catch((e) => {
  console.error(e.message.split("\n")[0]);
  process.exit(1);
});
