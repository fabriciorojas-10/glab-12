"""Genera las láminas HTML de terminal y de código que luego se fotografían con tools/laminas.cjs.

Las láminas de terminal usan la salida real guardada en qa/*.txt (sesión de PowerShell de BASTIAN-PC).
Las láminas de código leen los archivos del proyecto y muestran los números de línea reales.
"""
from html import escape
from pathlib import Path
import re

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "qa" / "laminas"
DESTINO.mkdir(parents=True, exist_ok=True)
for viejo in DESTINO.glob("*.html"):
    viejo.unlink()

ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")
PROMPT = "BASTIAN PS "
TERMINAL = "PowerShell de BASTIAN · salida registrada"
ESTILO = HtmlFormatter(style="one-dark")

BASE_CSS = """
body { margin:0; background:#fff; font-family:'Segoe UI',sans-serif }
article { box-sizing:border-box; width:1000px; padding:22px 28px 24px; border-radius:12px }
small { font-size:15px } h1 { font-size:26px; margin:4px 0 14px; font-weight:600 }
pre { margin:0; font:17px/1.42 Consolas,monospace; white-space:pre-wrap; overflow-wrap:anywhere }
.term { background:#152821; color:#e9f0e9 } .term small { color:#bad2c2 } .term .prompt { color:#a6e5cf }
.term .nota { color:#8fb3a0; font-style:italic }
.code { background:#23272e; color:#abb2bf } .code small { color:#8b93a3 } .code h1 { color:#e6e9ef }
.code .ln { color:#5c6370; user-select:none; display:inline-block; width:3.2ch; text-align:right; margin-right:1.6ch }
"""


def guardar(nombre, clase, origen, titulo, cuerpo_html):
    html = (
        '<!doctype html><html lang="es"><meta charset="utf-8"><style>'
        + BASE_CSS
        + ESTILO.get_style_defs(".highlight")
        + ".highlight, .highlight pre { background:transparent !important }"
        + f'</style><article class="{clase}"><small>{escape(origen)}</small><h1>{escape(titulo)}</h1>{cuerpo_html}</article>'
    )
    (DESTINO / f"{nombre}.html").write_text(html, encoding="utf-8")


def terminal(nombre, titulo, lineas):
    partes = []
    for linea in lineas:
        if linea.startswith(PROMPT):
            partes.append(f'<span class="prompt">{escape(linea)}</span>')
        elif linea.startswith("[…]"):
            partes.append(f'<span class="nota">{escape(linea)}</span>')
        else:
            partes.append(escape(linea))
    guardar(nombre, "term", TERMINAL, titulo, "<pre>" + "\n".join(partes) + "</pre>")


def codigo(nombre, titulo, ruta, desde, hasta, lenguaje="jsx"):
    """Muestra las líneas entre la primera que contiene `desde` y la primera posterior que contiene `hasta`."""
    lineas = (RAIZ / ruta).read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if desde in l)
    fin = next(i for i in range(ini, len(lineas)) if hasta in lineas[i])
    fragmento = "\n".join(lineas[ini : fin + 1])
    coloreado = highlight(fragmento, get_lexer_by_name(lenguaje), HtmlFormatter(nowrap=True, style="one-dark"))
    numeradas = [f'<span class="ln">{ini + 1 + k}</span>{l}' for k, l in enumerate(coloreado.rstrip("\n").split("\n"))]
    guardar(nombre, "code", ruta.replace("\\", "/"), titulo, '<div class="highlight"><pre>' + "\n".join(numeradas) + "</pre></div>")


def limpiar(texto):
    return ANSI.sub("", texto).replace("\r", "")


# ---------- Sesión real grabada con qa/sesion_bastian.ps1 ----------
sesion = limpiar((RAIZ / "qa" / "terminal-bastian.txt").read_text(encoding="utf-8"))
bloques = dict(re.findall(r"=== (\w+) ===\n(.*?)(?=\n=== |\Z)", sesion, re.S))
LAB = r"BASTIAN PS C:\Users\Usuario\Downloads\lab12"
PRJ = LAB + r"\ajax-react-lab"


def log(nombre):
    return [l for l in limpiar((RAIZ / "qa" / f"{nombre}.txt").read_text(encoding="utf-8")).splitlines() if l.strip()]


def sin_avisos(lineas):
    return [l for l in lineas if "DeprecationWarning" not in l and "trace-deprecation" not in l]


# ---------- Procedimiento ----------
cra = log("cra-instalacion")
interes = [l for l in cra if l.startswith(("Creating a new React app", "Installing react", "added ", "Initialized a git", "Created git commit", "Success!", "30 vulnerabilities"))]
tiempo = next(l for l in cra if l.startswith("real")).split()[1]
terminal(
    "L01-cra-crear",
    "Paso 1: creación del proyecto con Create React App",
    [
        f"{LAB}> npx create-react-app ajax-react-lab",
        *interes,
        f"[…] tiempo total medido: {tiempo} (la salida completa está en evidencias/cra-instalacion.txt)",
        f"{LAB}> cd ajax-react-lab",
    ],
)

def corto(lineas):
    return [l for l in lineas if not l.startswith(("To address", "  npm audit", "Run `npm audit`", "  run `npm fund`"))]

terminal(
    "L02-npm-axios-bootstrap",
    "Paso 2: instalación de Axios y React-Bootstrap",
    [
        f"{PRJ}> npm install axios",
        *corto(log("npm-axios")),
        f"{PRJ}> npm install react-bootstrap bootstrap",
        *corto(log("npm-bootstrap")),
    ],
)

inicio = sin_avisos(log("npm-start"))
desde = next(i for i, l in enumerate(inicio) if l.startswith("Starting the development server"))
terminal(
    "L03-npm-start",
    "Pasos 5, 8 y 10: npm start con el servidor de desarrollo",
    [
        f"{PRJ}> $env:HOST='127.0.0.1'; $env:PORT='3012'; $env:BROWSER='none'; npm start",
        *inicio[desde : desde + 6],
        "[…] el servidor queda abierto y recompila cada vez que se guarda un archivo:",
        *inicio[desde + 6 : desde + 12],
    ],
)

codigo("L04-index-bootstrap", "Corrección: index.js importa el CSS de Bootstrap", "ajax-react-lab/src/index.js", "import React", "import reportWebVitals", "jsx")
codigo("L05-characterlist", "Paso 3: CharacterList consulta SWAPI en componentDidMount", "ajax-react-lab/src/CharacterList.js", "class CharacterList", "render()", "jsx")

terminal("L06-proyecto", "Historial de commits, versiones y archivos del proyecto", [*bloques["Equipo"].strip().splitlines(), *bloques["Proyecto"].strip().splitlines()])

# ---------- Tarea: código ----------
T = "ajax-react-lab/src/tarea/"
codigo("L10-swapi", "swapi.js: Axios recorre todas las páginas de SWAPI", T + "swapi.js", "import axios", "milisegundos:", "js")
codigo("L11-useeffect", "Búsqueda en tiempo real: espera de 350 ms y AbortController", T + "BuscadorPersonajes.js", "const ESPERA_MS", "}, [texto, intento]);", "jsx")
codigo("L12-barra", "BarraBusqueda: campo controlado que avisa en cada tecla", T + "BarraBusqueda.js", "// Campo controlado", "</InputGroup>", "jsx")
codigo("L13-filtros", "filtros.js: rangos de peso y altura, y orden alfabético", T + "filtros.js", "export const RANGOS_PESO", "return filtrados.sort", "js")
codigo("L14-filtros-ui", "FiltrosPersonajes: selects de género, peso, altura y orden", T + "FiltrosPersonajes.js", "function FiltrosPersonajes", "</Row>", "jsx")
codigo("L15-render", "Resumen de la búsqueda con la petición que se hizo", T + "BuscadorPersonajes.js", "const visibles", '<div className="archivo-resumen"', "jsx")
codigo("L15b-render", "Resumen, mensaje de error con Reintentar y estado vacío", T + "BuscadorPersonajes.js", '<div className="archivo-resumen"', "</Row>", "jsx")
codigo("L16-tarjeta", "TarjetaPersonaje: datos normalizados y valores desconocidos", T + "TarjetaPersonaje.js", "const dato", "</dl>", "jsx")

# ---------- Tarea: verificación ----------
terminal("L20-swapi-consola", "SWAPI desde PowerShell: 10 por página y orden propio de la API", bloques["Swapi"].strip().splitlines())
build = sin_avisos(bloques["Build"].strip().splitlines())
fin = next(i for i, l in enumerate(build) if l.startswith("The project was built"))
terminal("L21-build", "Compilación de producción con npm run build", [*build[:fin], "[…] siguen las indicaciones de CRA para publicar la carpeta build"])

print("láminas:", len(list(DESTINO.glob("*.html"))))
