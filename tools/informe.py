"""Llena el GLAB S12 original (copia) con el desarrollo del procedimiento y de la tarea.

Conserva portada, encabezados, pies, consignas, código e imágenes de la guía. Solo agrega
contenido debajo de cada paso y de la tarea, y reemplaza las líneas de Observaciones y Conclusiones.
Uso: python tools/informe.py [url-del-repositorio]
"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image

root = Path(__file__).resolve().parents[1]
source = root / "referencias/GLAB-S12-ORIGINAL.docx"
assert hashlib.sha256(source.read_bytes()).hexdigest() == "4ebbee02a9f88618d92b73c158b017c2cc9d57fced585222a1bc32e7c7ecb7f1"
capturas = root / "entregables/capturas"
destino = root / "entregables/GLAB-S12-JMIRANDA-2026-02-COMPLETADO.docx"
REPOSITORIO = sys.argv[1] if len(sys.argv) > 1 else ""

doc = Document(source)
body = doc.element.body
blocks = list(body)


def texto(node):
    return "".join(t.text or "" for t in node.iter(qn("w:t")))


# Anclas de la guía: si la guía cambia, el script se detiene en vez de escribir en un lugar equivocado.
ANCLAS = {
    22: "Paso 1:", 26: "Esto creará", 29: "Paso 2:", 34: "Vamos a utilizar la biblioteca", 37: "Paso 3:", 41: "Paso 4:",
    45: "Paso 5:", 49: "Paso 6:", 54: "Paso 7:", 59: "Paso 8:", 63: "Paso 9:", 67: "Paso 10:", 77: "TAREA",
    78: "Puedes usar la misma api", 80: "https://developer.marvel.com/", 82: "Mejora Visual", 83: "Implementar un formulario",
    84: "Se debe mostrar en orden", 88: "Amplia para que muestre", 91: "Colocar capturas", 92: "OBSERVACIONES", 99: "CONCLUSIONES",
}
for i, inicio in ANCLAS.items():
    assert texto(blocks[i]).startswith(inicio), (i, texto(blocks[i])[:50])
for i, contenido in {24: "npx create-react-app", 27: "cd ajax-react-lab", 32: "npm install axios", 35: "npm install react-bootstrap", 43: "// src/App.js", 47: "npm start", 61: "npm start"}.items():
    assert blocks[i].tag == qn("w:tbl") and texto(blocks[i]).startswith(contenido), i
for i in (39, 52, 57, 65, 70):
    assert blocks[i].tag == qn("w:tbl") and blocks[i].xpath(".//w:drawing"), i

MODELO_TEXTO = blocks[26]
MODELO_VINETA = blocks[26]
tail = None
figura = 0
tabla_n = 0
ANCHO_UTIL = 6.4


def usar(i):
    global tail
    tail = blocks[i]


def en_recuadro(i):
    """Escribe dentro del recuadro vacío que la guía deja para la captura de npm start."""
    global tail
    tabla_guia = Table(blocks[i], doc._body)
    celda = tabla_guia.cell(0, 0)
    tcPr = celda._tc.tcPr
    for shd in tcPr.findall(qn("w:shd")) if tcPr is not None else []:
        tcPr.remove(shd)
    # El recuadro tenía alto mínimo y fondo gris para "pegar aquí". Se ajusta al contenido y no se parte entre páginas.
    for alto in blocks[i].iter(qn("w:trHeight")):
        alto.getparent().remove(alto)
    _marcar_fila(tabla_guia.rows[0], "w:cantSplit")
    vacio = celda.paragraphs[0]._p
    tail = vacio
    return vacio


def quitar(p_el):
    p_el.getparent().remove(p_el)


def _insertar(p_el):
    global tail
    tail.addnext(p_el)
    tail = p_el
    return Paragraph(p_el, doc._body)


def _limpiar(p_el):
    for r in list(p_el):
        if r.tag != qn("w:pPr"):
            p_el.remove(r)
    return p_el


def _run(par, txt, bold=False, italic=False, size=None, color=None, mono=False):
    r = par.add_run(txt)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if mono:
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
    return r


def parrafo(partes, keep=False, align="j", antes=None, despues=6):
    """partes: str o lista de (texto, estilo) con estilo en {'', 'b', 'i', 'bi', 'c'} (c = código)."""
    p = _insertar(_limpiar(deepcopy(MODELO_TEXTO)))
    if isinstance(partes, str):
        partes = [(partes, "")]
    for t, est in partes:
        _run(p, t, bold="b" in est, italic="i" in est, mono="c" in est, size=10 if "c" in est else None)
    f = p.paragraph_format
    f.keep_with_next = keep
    f.keep_together = True
    f.space_after = Pt(despues)
    if antes is not None:
        f.space_before = Pt(antes)
    if align == "j":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def subtitulo(t, nivel=1):
    p = parrafo([(t, "b")], keep=True, antes=10 if nivel == 1 else 6, despues=4, align=None)
    color = RGBColor(0x1F, 0x4E, 0x79) if nivel == 1 else RGBColor(0x2E, 0x5E, 0x6E)
    for r in p.runs:
        r.font.color.rgb = color
    return p


def vineta(partes, keep=False):
    p = _insertar(_limpiar(deepcopy(MODELO_VINETA)))
    if isinstance(partes, str):
        partes = [(partes, "")]
    for t, est in partes:
        _run(p, t, bold="b" in est, italic="i" in est, mono="c" in est, size=10 if "c" in est else None)
    p.paragraph_format.keep_together = True
    p.paragraph_format.keep_with_next = keep
    p.paragraph_format.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def fig(nombre, titulo, nota, ancho=6.0, alto_max=5.0):
    """Título numerado en cursiva, la captura con borde gris y una nota explicativa debajo."""
    global figura
    ruta = capturas / f"{nombre}.png"
    with Image.open(ruta) as im:
        w, h = im.size
    ancho = min(ancho, alto_max * w / h, ANCHO_UTIL)
    figura += 1
    cap = parrafo([(f"Figura {figura}. ", "bi"), (titulo, "i")], keep=True, antes=8, despues=3, align=None)
    p = _insertar(_limpiar(deepcopy(MODELO_TEXTO)))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(str(ruta), width=Inches(ancho))
    _borde_imagen(p)
    parrafo([("Nota. ", "i"), (nota, "")], despues=8)
    return cap


def _borde_imagen(p):
    for pic in p._p.iter(qn("pic:spPr")):
        ln = OxmlElement("a:ln")
        ln.set("w", "6350")
        fill = OxmlElement("a:solidFill")
        clr = OxmlElement("a:srgbClr")
        clr.set("val", "BFBFBF")
        fill.append(clr)
        ln.append(fill)
        pic.append(ln)


def _sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def _marcar_fila(fila, etiqueta):
    trPr = fila._tr.get_or_add_trPr()
    el = OxmlElement(etiqueta)
    el.set(qn("w:val"), "true")
    trPr.append(el)


def tabla(titulo, encabezados, filas, anchos, nota, size=9):
    global tail, tabla_n
    tabla_n += 1
    parrafo([(f"Tabla {tabla_n}. ", "bi"), (titulo, "i")], keep=True, antes=8, despues=3, align=None)
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, (c, txt) in enumerate(zip(t.rows[0].cells, encabezados)):
        c.width = Inches(anchos[i])
        _run(c.paragraphs[0], txt, bold=True, size=size, color="FFFFFF")
        _sombrear(c, "1F4E79")
    _marcar_fila(t.rows[0], "w:tblHeader")
    for k, fila in enumerate(filas):
        cells = t.add_row().cells
        _marcar_fila(t.rows[-1], "w:cantSplit")
        for i, txt in enumerate(fila):
            cells[i].width = Inches(anchos[i])
            par = cells[i].paragraphs[0]
            _run(par, txt, bold=(i == 0), size=size, mono=(i == 0))
            par.paragraph_format.space_after = Pt(0)
            if k % 2 == 1:
                _sombrear(cells[i], "EAF1F8")
    tail.addnext(t._tbl)
    tail = t._tbl
    parrafo([("Nota. ", "i"), (nota, "")], antes=4, despues=8)
    return t


def vineta(partes, keep=False):
    """Viñeta simple con sangría francesa (la guía no trae un párrafo de lista que copiar)."""
    p = parrafo([("•\t", "")] + ([(partes, "")] if isinstance(partes, str) else partes), keep=keep, despues=3)
    f = p.paragraph_format
    f.left_indent = Inches(0.3)
    f.first_line_indent = Inches(-0.2)
    f.tab_stops.add_tab_stop(Inches(0.3))
    return p


def pila(nombres, nombre):
    """Apila capturas reales de la misma ventana (sin modificarlas) separadas por una franja gris."""
    ims = [Image.open(capturas / f"{n}.png") for n in nombres]
    sep = 24
    lienzo = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims) + sep * (len(ims) - 1)), "#d9d9d9")
    y = 0
    for im in ims:
        lienzo.paste(im, (0, y))
        y += im.height + sep
    lienzo.save(capturas / f"{nombre}.png")


def par_de_capturas(izquierda, derecha, nombre):
    """Une dos capturas reales lado a lado (sin modificarlas) para mostrarlas como una sola figura."""
    a, b = Image.open(capturas / f"{izquierda}.png"), Image.open(capturas / f"{derecha}.png")
    sep = 40
    lienzo = Image.new("RGB", (a.width + b.width + sep, max(a.height, b.height)), "white")
    lienzo.paste(a, (0, 0))
    lienzo.paste(b, (a.width + sep, 0))
    lienzo.save(capturas / f"{nombre}.png")


# Los títulos de paso de la guía no deben quedar solos al final de una página.
for i in (22, 23, 26, 29, 30, 34, 37, 38, 41, 42, 45, 46, 49, 54, 56, 59, 60, 63, 67, 69, 77, 78, 82, 83, 84, 88, 91, 92, 99):
    Paragraph(blocks[i], doc._body).paragraph_format.keep_with_next = True

# ================================================================ Portada
alumno = Table(blocks[5], doc._body).rows[1].cells[0].paragraphs[0]
for r in alumno.runs:
    r.text = ""
_run(alumno, "Fabricio Sebastián Rojas Agüero")
alumno.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ================================================================ Paso 1
usar(28)
parrafo("Ejecuté el comando dentro de la carpeta lab12 desde PowerShell. Create React App descargó más de mil doscientos paquetes y creó el repositorio Git del proyecto con su primer commit. Después de cada paso de la guía hice un commit propio para dejar registro del avance.")
fig("L01-cra-crear", "Creación del proyecto ajax-react-lab con Create React App.",
    "Salida real en mi equipo BASTIAN-PC. La instalación tardó 2 min 39 s y terminó con «Success!». Al final npm informa 30 vulnerabilidades en dependencias de react-scripts. No ejecuté npm audit fix --force porque ese comando cambia react-scripts por una versión que rompe el proyecto.",
    alto_max=3.4)

# ================================================================ Paso 2
usar(36)
fig("L02-npm-axios-bootstrap", "Instalación de Axios, React-Bootstrap y Bootstrap.",
    "Axios agregó 2 paquetes y React-Bootstrap con Bootstrap agregó 32. Las versiones que quedaron instaladas fueron axios 1.22.0, react-bootstrap 2.10.10 y bootstrap 5.3.9 (se comprueban en la Figura 32).",
    alto_max=2.8)

# ================================================================ Paso 3
usar(40)
parrafo([("Cómo funciona CharacterList. ", "b"),
         ("Es un componente de clase. Su estado empieza con una lista vacía y, cuando el componente aparece en pantalla, componentDidMount hace la petición GET a SWAPI con Axios. Si la respuesta llega bien, setState guarda response.data.results y React vuelve a dibujar las tarjetas. Si falla, el error solo se muestra en la consola.", "")])
fig("L05-characterlist", "CharacterList.js en mi proyecto: la petición Ajax en componentDidMount.",
    "Copié el código de la guía tal cual. Las líneas 12 a 20 son la parte Ajax: axios.get devuelve una promesa, then recibe la respuesta y catch atrapa el error. La página no se recarga en ningún momento.",
    alto_max=3.8)

# ================================================================ Paso 4
usar(44)
parrafo("Reemplacé App.js con este código. Al ejecutarlo noté que el título «Personajes de Star Wars» sale dos veces, porque App pone un h1 y CharacterList ya tiene su propio h2 con el mismo texto. Lo dejé igual que la guía para respetar el procedimiento y lo anoté en las observaciones.")

# ================================================================ Paso 5
usar(48)
fig("L03-npm-start", "Servidor de desarrollo de Create React App en ejecución.",
    "Usé el puerto 3012 para no chocar con otros proyectos. Dejé el servidor abierto durante todo el laboratorio; cada vez que guardaba un archivo volvía a compilar con «Compiled successfully!». Quité de la imagen los avisos de obsolescencia de webpack, que están completos en evidencias/npm-start.txt.",
    alto_max=3.6)
fig("p05-characterlist-sin-css", "Resultado del paso 5 con el código exacto de la guía.",
    "Los 10 personajes sí llegan desde SWAPI, pero las tarjetas no tienen estilo: no hay columnas, bordes ni espacios. La causa es que la guía instala bootstrap pero nunca importa su hoja de estilos, y React-Bootstrap solo genera las clases.",
    alto_max=3.0)
fig("L04-index-bootstrap", "Corrección en src/index.js: importación del CSS de Bootstrap.",
    "Agregué la línea 3 antes de index.css. Es la instalación que indica la documentación de React-Bootstrap. Con esta sola línea las clases de Container, Row, Col y Card empiezan a funcionar.",
    alto_max=1.6)
fig("p05-characterlist-bootstrap", "Resultado del paso 5 con el CSS de Bootstrap importado.",
    "Ahora los personajes se ven en tarjetas, cuatro por fila en una pantalla ancha. Se nota también el título repetido del paso 4 (h1 de App y h2 de CharacterList).",
    alto_max=3.4)

# ================================================================ Paso 6 y 7
usar(53)
parrafo([("Qué hace DataLoader. ", "b"),
         ("Guarda tres datos en su estado: los elementos, si está cargando y nada más. Al pulsar el botón cambia cargando a true y con setTimeout espera dos segundos antes de poner tres elementos fijos. No hay ninguna petición de red: sirve para ver cómo cambia la interfaz mientras se espera una respuesta, pero no es Ajax real.", "")])
usar(58)
parrafo("Cambié App.js para mostrar DataLoader en lugar de CharacterList. El archivo CharacterList.js sigue en src, solo deja de usarse.")

# ================================================================ Paso 8
usar(62)
pila(["p08-dataloader-inicial", "p08-dataloader-cargando", "p08-dataloader-datos"], "p08-dataloader-estados")
fig("p08-dataloader-estados", "Los tres estados de DataLoader: inicial, cargando y con datos.",
    "Arriba, la página recién abierta con «No hay datos disponibles.». En medio, justo después de pulsar «Cargar Datos»: el botón se desactiva y cambia a «Cargando...». Abajo, dos segundos después, la lista con Elemento 1, 2 y 3.",
    ancho=5.0, alto_max=3.2)

# ================================================================ Paso 9
usar(66)
parrafo([("Qué hace CharacterLoader. ", "b"),
         ("Junta las dos ideas anteriores: tiene el botón y el estado de carga de DataLoader, pero en lugar de setTimeout hace la petición real a SWAPI con Axios. El comentario del código dice «Simulamos una petición Ajax», aunque en este componente la petición sí es real; lo comprobé en la pestaña de red del navegador.", "")])

# ================================================================ Paso 10
usar(70)
# Estas dos pantallas solo tienen contenido en el centro: se recorta el margen blanco de los lados.
for n in ("p10-characterloader-inicial", "p10-characterloader-cargando"):
    with Image.open(capturas / f"{n}.png") as im:
        im.crop((450, 0, im.width - 450, im.height)).save(capturas / f"{n}-centro.png")
pila(["p10-characterloader-inicial-centro", "p10-characterloader-cargando-centro"], "p10-characterloader-estados")
fig("p10-characterloader-estados", "CharacterLoader antes y durante la petición.",
    "Arriba, el estado inicial: solo el título y el botón «Cargar Personajes». Abajo, mientras espera la respuesta de SWAPI: el botón queda desactivado con el texto «Cargando Personajes...».",
    alto_max=1.8)
fig("p10-characterloader-datos", "CharacterLoader con la respuesta de SWAPI.",
    "Llegan los 10 personajes de la primera página con su género y año de nacimiento. SWAPI tiene 82 personajes, pero la guía solo pide la primera página; la tarea resuelve esa limitación.",
    alto_max=3.6)
# Los párrafos vacíos que dejaba la guía antes de TAREA se reemplazan por un salto de página.
for node in blocks[72:77]:
    body.remove(node)
Paragraph(blocks[77], doc._body).paragraph_format.page_break_before = True

# ================================================================ TAREA: elección de API y resumen
usar(81)
parrafo("Elegí SWAPI (la misma API del procedimiento) porque permite buscar por nombre con el parámetro search y porque sus personajes traen peso, altura y género, que son justo los datos que pide la tarea para los filtros.")
tabla("Cómo resolví cada punto de la tarea.",
      ["Requisito", "Cómo lo resolví", "Evidencia"],
      [
          ["Mejora visual", "Bootstrap 5 con React-Bootstrap y una identidad propia: cabecera oscura, acento ámbar, tarjetas con avatar e insignia de género. Diseño adaptable a celular.", "Figuras 26 a 29"],
          ["Búsqueda en tiempo real", "Campo controlado. Cada cambio programa una petición a /people/?search= que sale 350 ms después de la última tecla; si se escribe otra letra, la anterior se cancela.", "Figuras 12 a 17"],
          ["Orden alfabético", "localeCompare con reglas del español sobre los resultados recibidos, con opción A → Z o Z → A.", "Figuras 15, 18 y 19"],
          ["Más de 10 resultados", "swapi.js sigue el enlace next de SWAPI hasta la última página y junta todos los personajes.", "Figuras 11 y 20 a 22"],
          ["Más filtros", "Género, rango de peso y rango de altura, combinables entre sí y con la búsqueda.", "Figuras 23 a 25"],
          ["Capturas", "Capturas del código con número de línea y de la aplicación en ejecución.", "Figuras 11 a 33"],
      ],
      [1.35, 3.55, 1.5],
      "Los números de figura corresponden a las capturas de este informe. Todo el código de la tarea está en src/tarea y el procedimiento sigue intacto en src.")

# ================================================================ TAREA: desarrollo
usar(91)
subtitulo("1. Servicio Ajax con Axios")
parrafo("Separé las peticiones en src/tarea/swapi.js para que los componentes no dependan de la forma en que responde la API. Ahí también se normalizan los datos: SWAPI envía el peso como texto, a veces con coma de miles («1,358») y a veces como «unknown».")
fig("L10-swapi", "swapi.js: búsqueda con todas las páginas y datos normalizados.",
    "buscarPersonajes pide /people/?search=texto y, mientras la respuesta traiga un enlace next, pide la página siguiente (líneas 33 a 37). El parámetro signal permite cancelar la petición si la persona sigue escribiendo. aNumero convierte el peso y la altura a número o null.",
    alto_max=6.2)

subtitulo("2. Búsqueda en tiempo real")
parrafo("La búsqueda no tiene botón: el campo está controlado por el estado texto y un useEffect reacciona a cada cambio. Para no lanzar una petición por cada letra, el efecto espera 350 ms. Si llega otra letra antes, la función de limpieza borra el temporizador y aborta la petición pendiente con AbortController.")
fig("L12-barra", "BarraBusqueda: campo controlado con indicador de carga.",
    "onChange avisa al componente padre en cada tecla. A la derecha del campo se ve un Spinner mientras hay una consulta en curso y un check cuando terminó. El botón Limpiar aparece solo cuando hay texto.",
    alto_max=4.2)
fig("L11-useeffect", "useEffect de BuscadorPersonajes: espera de 350 ms y cancelación.",
    "Las líneas 44 a 47 son la clave: al cambiar texto, React ejecuta primero la limpieza del efecto anterior (clearTimeout y abort) y después programa la nueva petición. axios.isCancel evita mostrar como error una petición que yo mismo cancelé.",
    alto_max=4.6)
fig("t03-escribiendo", "Mientras escribo «sky».",
    "Captura tomada justo después de la última tecla. El spinner gira en el campo, el resumen dice «Consultando SWAPI…» y las tarjetas anteriores se atenúan en lugar de desaparecer.",
    alto_max=2.6)
peticiones = json.loads((root / "evidencias/peticiones-sky.json").read_text(encoding="utf-8"))
enviadas = [p["url"] for p in peticiones if p["estado"] == "enviada"]
assert enviadas == ["https://swapi.dev/api/people/?search=sky"], enviadas
fig("t04-busqueda-sky", "Resultado de la búsqueda «sky».",
    f"Escribí las tres letras con 120 ms entre una y otra. El registro de red guardado en evidencias/peticiones-sky.json muestra una sola petición, {enviadas[0].replace('https://swapi.dev/api', '')}, en lugar de tres (s, sk, sky). Aparecen 3 personajes en orden alfabético: Anakin, Luke y Shmi Skywalker.",
    alto_max=3.6)
fig("L20-swapi-consola", "La misma búsqueda hecha directamente a SWAPI desde PowerShell.",
    "SWAPI devuelve Luke, Anakin y Shmi en ese orden, así que el orden alfabético de la Figura 15 lo pone mi aplicación. La segunda consulta confirma que la API tiene 82 personajes y entrega solo 10 por página, con un enlace next a la página 2.",
    alto_max=2.4)
fig("t05-busqueda-dar", "Búsqueda «dar».",
    "La búsqueda encuentra el texto en cualquier parte del nombre: Biggs Darklighter, Darth Maul y Darth Vader.",
    alto_max=3.6)

subtitulo("3. Orden alfabético")
fig("L13-filtros", "filtros.js: rangos de peso y altura, filtrado y orden.",
    "aplicarFiltros primero descarta los personajes que no cumplen los filtros y luego ordena con localeCompare en español (línea 40). La opción sensitivity: 'base' hace que las tildes y las mayúsculas no cambien el orden. El orden Z → A usa la misma comparación invertida.",
    alto_max=6.2)
fig("t09-altura-za", "Orden Z → A con el filtro de altura «Más de 185 cm».",
    "Con la búsqueda «a» quedan 19 de 58 personajes que miden más de 185 cm, ordenados de la Z a la A: Yarael Poof, Wat Tambor, Taun We, Tarfful y siguen.",
    alto_max=3.3)

subtitulo("4. Más de 10 resultados")
fig("t01-inicio", "Pantalla inicial con todos los personajes de SWAPI.",
    "Con el campo vacío la aplicación pide /people/ y recorre las 9 páginas. El resumen indica «82 de 82 personajes» y la etiqueta gris muestra la petición, el número de páginas y el tiempo que tardó.",
    alto_max=3.3)
fig("t02-final-de-la-lista", "Final de la misma lista.",
    "Al bajar hasta el final aparecen los últimos personajes en orden alfabético, hasta Yoda y Zam Wesell. Con el código de la guía la lista se detenía en el décimo personaje.",
    alto_max=3.3)
fig("t06-busqueda-a", "Búsqueda «a» con 58 resultados.",
    "Esta búsqueda ocupa 6 páginas de SWAPI y se muestran las 58 coincidencias juntas, no solo las 10 de la primera página.",
    alto_max=3.3)

subtitulo("5. Filtros de género, peso y altura")
parrafo("Los filtros trabajan sobre los resultados que ya llegaron, así que responden al instante y no hacen nuevas peticiones. Las opciones de género se arman con los géneros presentes en la búsqueda actual, traducidos al español.")
fig("L14-filtros-ui", "FiltrosPersonajes: cuatro selects generados con una sola función.",
    "La función select (líneas 7 a 20) crea cada control con su etiqueta. Los cambios suben al padre con onCambiar(campo, valor) y «Quitar filtros» vuelve a FILTROS_INICIALES.",
    alto_max=5.4)
fig("t07-filtro-genero", "Búsqueda «a» filtrada por género Femenino.",
    "Quedan 13 de 58 personajes, todos con la insignia rosada «Femenino», y siguen en orden alfabético.",
    alto_max=3.3)
fig("t08-filtro-genero-peso", "Filtros combinados: Femenino y menos de 50 kg.",
    "Solo cumplen las dos condiciones Leia Organa (49 kg) y Padmé Amidala (45 kg). Los personajes con peso desconocido no entran en este rango; tienen su propia opción «Peso desconocido».",
    alto_max=3.6)

subtitulo("6. Mejora visual")
parrafo("Mis decisiones de diseño fueron estas:", keep=True)
for linea in [
    [("Identidad: ", "b"), ("la llamé «Archivo de personajes». La cabecera es azul noche con un degradado suave y el acento es ámbar. El fondo es color papel en lugar de blanco puro.", "")],
    [("Tipografía: ", "b"), ("Sora en los títulos e Inter en el texto, instaladas con @fontsource para que no dependan de internet.", "")],
    [("Tarjetas: ", "b"), ("un avatar con las iniciales, una insignia de color por género y los datos en dos columnas. Los valores «unknown» se muestran como «Desconocido».", "")],
    [("Rejilla adaptable: ", "b"), ("Row y Col de Bootstrap muestran 4 tarjetas por fila en escritorio, 3 o 2 en pantallas medianas y 1 en el celular.", "")],
]:
    vineta(linea)
fig("L16-tarjeta", "TarjetaPersonaje: avatar, insignia de género y datos.",
    "dato() da formato al número con la configuración regional de Perú y escribe «Desconocido» cuando el valor es null. El color de la insignia sale de la clase genero-… definida en archivo.css.",
    alto_max=4.7)
fig("L15-render", "BuscadorPersonajes: cabecera, filtros y estado.",
    "visibles es la lista ya filtrada y ordenada, y generos arma las opciones del primer select. La cabecera agrupa el título, la descripción y la barra de búsqueda.",
    alto_max=4.0)
fig("L15b-render", "Resumen de la petición, mensaje de error y rejilla de tarjetas.",
    "El resumen dice cuántos personajes se muestran de cuántos encontró SWAPI. Si hubo error aparece la alerta con «Reintentar», que suma 1 a intento para repetir el efecto. Si no hay coincidencias se muestra un mensaje en lugar de una página vacía.",
    alto_max=5.6)
with Image.open(capturas / "t13-movil.png") as im:
    mitad = im.height // 2
    im.crop((0, 0, im.width, mitad)).save(capturas / "t13-movil-arriba.png")
    im.crop((0, mitad, im.width, im.height)).save(capturas / "t13-movil-abajo.png")
par_de_capturas("t13-movil-arriba", "t13-movil-abajo", "t13-movil-dos-partes")
fig("t13-movil-dos-partes", "Vista en un celular de 390 px de ancho (la página completa partida en dos).",
    "En el celular los filtros se apilan uno debajo del otro y las tarjetas ocupan todo el ancho. La lupa se oculta para que el campo de búsqueda tenga más espacio. La imagen de la derecha es la continuación de la izquierda.",
    alto_max=5.0)

subtitulo("7. Casos especiales")
fig("t10-sin-coincidencias", "Búsqueda sin resultados.",
    "Con «yoda2» SWAPI responde con 0 resultados y la aplicación lo dice con un mensaje y una sugerencia, en vez de dejar el espacio en blanco.",
    alto_max=3.2)
pila(["t11-error-red", "t12-reintento-ok"], "t11-t12-error-y-reintento")
fig("t11-t12-error-y-reintento", "Sin conexión con SWAPI y recuperación con Reintentar.",
    "Para esta prueba bloqueé las peticiones a swapi.dev desde el navegador de pruebas. Arriba se ve la alerta roja con el botón «Reintentar». Abajo, después de quitar el bloqueo y pulsar el botón, la lista vuelve a cargar los 82 personajes.",
    alto_max=5.0)

subtitulo("8. Verificación")
fig("L06-proyecto", "Equipo, commits, versiones y archivos del proyecto.",
    "Sesión de PowerShell en BASTIAN-PC. El historial tiene un commit por cada etapa: los pasos de la guía, la corrección de Bootstrap y la tarea. El procedimiento quedó en src y la tarea en src/tarea.",
    alto_max=7.6)
fig("L21-build", "Compilación de producción.",
    "npm run build terminó con «Compiled successfully.» El JavaScript final pesa 101 kB comprimido con gzip, que incluye React, Axios y React-Bootstrap.",
    alto_max=2.9)
tabla("Pruebas funcionales realizadas en el navegador.",
      ["Prueba", "Acción", "Resultado"],
      [
          ["Carga inicial", "Abrir la aplicación", "82 de 82 personajes, 9 páginas de SWAPI, en orden A → Z."],
          ["Tiempo real", "Escribir «sky»", "Una sola petición después de la última tecla. 3 resultados ordenados."],
          ["Coincidencia parcial", "Escribir «dar»", "Biggs Darklighter, Darth Maul y Darth Vader."],
          ["Más de 10", "Escribir «a»", "58 resultados reunidos de 6 páginas."],
          ["Filtro de género", "Femenino", "13 de 58, todos femeninos."],
          ["Filtros combinados", "Femenino y menos de 50 kg", "Leia Organa y Padmé Amidala."],
          ["Orden inverso", "Más de 185 cm y Z → A", "19 personajes de Yarael Poof hacia la A."],
          ["Sin resultados", "Escribir «yoda2»", "Mensaje «Sin coincidencias»."],
          ["Sin red", "Bloquear swapi.dev y luego Reintentar", "Alerta de error y recuperación de los 82 personajes."],
          ["Consola", "Revisar errores en todas las pruebas", "Sin errores, salvo el fallo de red provocado a propósito en la prueba anterior."],
      ],
      [1.35, 2.0, 3.05],
      "Hice estas pruebas con Microsoft Edge sobre el servidor de desarrollo en el puerto 3012. Las capturas de este informe salen de esas mismas pruebas.")

if REPOSITORIO:
    subtitulo("Entrega del código")
    parrafo([("Repositorio de GitHub: ", "b"), (REPOSITORIO, "")], align=None)
    parrafo("El repositorio contiene el proyecto ajax-react-lab con el procedimiento en src y la tarea en src/tarea, además de las evidencias. El README explica cómo instalarlo y ejecutarlo. No incluye node_modules ni la carpeta build, que se regeneran con npm install y npm run build.")

# ================================================================ Observaciones y conclusiones
observaciones = [
    "La guía instala bootstrap pero no importa su hoja de estilos, por eso en el paso 5 las tarjetas salieron sin formato. Lo resolví agregando import 'bootstrap/dist/css/bootstrap.min.css' en index.js, como indica la documentación de React-Bootstrap.",
    "En el paso 4 el título «Personajes de Star Wars» aparece dos veces, porque App y CharacterList tienen cada uno su encabezado. También noté que las listas usan el índice como key; en la tarea usé el id de cada personaje.",
    "DataLoader no hace una petición real: solo espera dos segundos con setTimeout. En cambio, CharacterLoader sí consulta SWAPI, aunque su comentario diga «Simulamos una petición Ajax». Ese comentario puede confundir al leer el código.",
    "SWAPI entrega solo 10 personajes por página y en su propio orden. Para mostrar más de 10 tuve que seguir el enlace next, y el orden alfabético lo hice en la aplicación. Además, el peso viene como texto con valores como «1,358» o «unknown» que tuve que convertir.",
    "Create React App ya no se mantiene: mostró 30 vulnerabilidades en npm audit y varios avisos de obsolescencia al iniciar. Aun así compiló sin errores con React 19.3.1. No usé npm audit fix --force porque reemplaza react-scripts por una versión incompatible.",
]
conclusiones = [
    "Entendí que Ajax permite pedir datos al servidor sin recargar la página. Con Axios la petición devuelve una promesa, y al guardar la respuesta en el estado React vuelve a dibujar solo lo que cambió.",
    "Comparé dos formas de hacer la carga: componentDidMount en los componentes de clase de la guía y useEffect en la tarea. Con useEffect la petición se repite sola cada vez que cambia el texto, y eso fue lo que hizo posible la búsqueda en tiempo real.",
    "Aprendí que una búsqueda en tiempo real necesita controlar las peticiones. Con la espera de 350 ms y AbortController, al escribir «sky» salió una sola petición en lugar de tres, y una respuesta vieja no puede reemplazar a la más reciente.",
    "Separar el trabajo me ayudó a ordenar la aplicación: la búsqueda la hace SWAPI, mientras que los filtros y el orden se aplican en el navegador. Por eso los filtros responden al instante sin hacer nuevas peticiones.",
    "Con React-Bootstrap y un CSS propio logré una interfaz clara que también funciona en el celular. Mostrar los estados de carga, de lista vacía y de error con «Reintentar» hace que la aplicación se entienda aunque la API tarde o falle.",
]
for inicio, respuestas in [(93, observaciones), (100, conclusiones)]:
    for i, resp in enumerate(respuestas, inicio):
        node = blocks[i]
        assert set(texto(node)) == {"_"}, i
        piezas = list(node.iter(qn("w:t")))
        piezas[0].text = resp
        for pz in piezas[1:]:
            pz.text = ""
        par = Paragraph(node, doc._body)
        par.paragraph_format.keep_together = True
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(6)

# Quita los párrafos vacíos del final que generaban una página en blanco.
for node in blocks[105:]:
    if node.tag == qn("w:p") and not texto(node).strip() and not node.xpath(".//w:drawing|.//w:pict|.//w:sectPr"):
        body.remove(node)

ajustes = doc.settings.element
if ajustes.find(qn("w:doNotAutoCompressPictures")) is None:
    ajustes.append(OxmlElement("w:doNotAutoCompressPictures"))

doc.core_properties.author = "Fabricio Sebastián Rojas Agüero"
doc.save(destino)

# Verificación: todo el texto original sigue presente y en el mismo orden.
final = Document(destino)
originales = [texto(n) for n in Document(source).element.body if texto(n).strip() and not set(texto(n)) <= {"_"}]
nuevos = iter(texto(n) for n in final.element.body)
for o in originales:
    if o.startswith("Alumno"):
        continue
    assert any(x == o for x in nuevos), o[:60]
imagenes_guia = 10
assert len(final.inline_shapes) == imagenes_guia + figura, (len(final.inline_shapes), figura)
print(f"Informe generado: {destino.name}. Figuras: {figura}. Tablas: {tabla_n}.")
