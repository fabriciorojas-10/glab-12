"""Arma el ZIP de entrega sin node_modules, compilaciones, perfiles ni credenciales."""
from pathlib import Path
import zipfile

raiz = Path(__file__).resolve().parent.parent
salida = raiz / "entregables" / "GLAB12-AJAX-SERVICIOS-WEB-ENTREGA.zip"
excluir = {"node_modules", "dist", "build", "__pycache__", ".git", "qa", ".venv"}
evidencias = []  # los registros ya están en la carpeta evidencias/

if salida.exists():
    salida.unlink()
with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
    for ruta in sorted(raiz.rglob("*")):
        rel = ruta.relative_to(raiz)
        if ruta.is_dir() or excluir & set(rel.parts) or ruta == salida or ruta.name.startswith("~$"):
            continue
        z.write(ruta, Path("lab12") / rel)
    for nombre in evidencias:
        z.write(raiz / "qa" / nombre, Path("lab12") / "evidencias" / nombre)

with zipfile.ZipFile(salida) as z:
    assert z.testzip() is None
    nombres = z.namelist()
sospechosos = [n for n in nombres if any(s in n.lower() for s in (".env", "secret", "token", "password", "cookie", "node_modules", "edge-perfil"))]
assert not sospechosos, sospechosos
print(f"{salida.name}: {len(nombres)} archivos, {salida.stat().st_size / 1e6:.2f} MB")
