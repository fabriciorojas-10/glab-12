// Servicio Ajax de la tarea: consulta SWAPI con Axios y recorre todas las páginas de resultados.
import axios from 'axios';

const API = axios.create({ baseURL: 'https://swapi.dev/api', timeout: 15000 });

// Convierte "1,358" o "77" en número. "unknown" y "n/a" quedan como null.
const aNumero = (valor) => {
  const n = Number(String(valor).replace(',', ''));
  return Number.isFinite(n) ? n : null;
};

export const normalizar = (p) => ({
  id: p.url.split('/').filter(Boolean).pop(),
  nombre: p.name,
  genero: p.gender,
  altura: aNumero(p.height),
  peso: aNumero(p.mass),
  nacimiento: p.birth_year,
  cabello: p.hair_color,
  ojos: p.eye_color,
  peliculas: p.films.length,
});

// SWAPI devuelve 10 personajes por página. Se piden todas las páginas siguiendo "next"
// para mostrar todos los resultados de la búsqueda y no solo los 10 primeros.
export async function buscarPersonajes(texto, signal) {
  const inicio = performance.now();
  let respuesta = await API.get('/people/', { params: { search: texto }, signal });
  const { count } = respuesta.data;
  const personajes = [...respuesta.data.results];
  let paginas = 1;

  while (respuesta.data.next) {
    respuesta = await API.get(respuesta.data.next, { signal });
    personajes.push(...respuesta.data.results);
    paginas += 1;
  }

  return {
    personajes: personajes.map(normalizar),
    total: count,
    paginas,
    milisegundos: Math.round(performance.now() - inicio),
  };
}
