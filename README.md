# GLAB 12 · Ajax y servicios web en React

Proyecto Create React App con Axios y React-Bootstrap que consume [SWAPI](https://swapi.dev/). Se probó en Windows con Node.js 24 y npm 11.

| Carpeta | Contenido |
|---|---|
| `ajax-react-lab/` | El proyecto. Los pasos de la guía están en `src/` (CharacterList, DataLoader, CharacterLoader) y la tarea en `src/tarea/`. |
| `entregables/` | Informe en Word y PDF, y las capturas numeradas que usa. |
| `evidencias/` | Salidas reales de la instalación, del servidor, de la sesión de PowerShell y el registro de peticiones de la búsqueda «sky». |
| `tools/` | Scripts que generan las capturas, las láminas de terminal y código, el informe y el ZIP. |

## Ejecutar

```powershell
./INICIAR.ps1
```

Abre <http://127.0.0.1:3012/>. La primera vez instala las dependencias con `npm ci`. Necesita conexión a internet, porque los datos llegan de SWAPI.

## Tarea: Archivo de personajes

- **Búsqueda en tiempo real.** El campo no tiene botón. Cada cambio programa una petición a `/people/?search=` que sale 350 ms después de la última tecla; si se escribe otra letra antes, el temporizador se borra y la petición anterior se cancela con `AbortController`.
- **Orden alfabético.** Los resultados se ordenan con `localeCompare` en español, de la A a la Z o al revés.
- **Más de 10 resultados.** SWAPI entrega 10 personajes por página. `src/tarea/swapi.js` sigue el enlace `next` hasta la última página, así que se ven los 82 personajes o todas las coincidencias de la búsqueda.
- **Filtros.** Género, rango de peso y rango de altura. Se aplican sobre los resultados ya recibidos, sin nuevas peticiones.
- **Diseño.** Bootstrap 5 con una identidad propia (`src/tarea/archivo.css`), fuentes Sora e Inter instaladas con @fontsource y una rejilla que pasa a una columna en el celular.
- **Estados.** Indicador de carga, mensaje cuando no hay coincidencias y alerta con «Reintentar» si SWAPI no responde.

## Procedimiento de la guía

Los componentes de la guía siguen en `src/` tal como se copiaron. Para ver uno de ellos, cambia el componente que renderiza `src/App.js`. La única corrección fue importar `bootstrap/dist/css/bootstrap.min.css` en `src/index.js`, porque la guía instala Bootstrap pero no carga su hoja de estilos.

## Comprobación

```powershell
cd ajax-react-lab
npm.cmd run build
```

La compilación termina con «Compiled successfully.». Create React App muestra avisos de obsolescencia y `npm audit` informa 30 vulnerabilidades en dependencias de `react-scripts`; no se usó `npm audit fix --force` porque cambia `react-scripts` por una versión incompatible.

`src/App.test.js` es la prueba de ejemplo que crea Create React App y no se adaptó a la tarea.
