// Reglas de filtrado y orden. Se aplican sobre los personajes que ya llegaron por Ajax.

export const RANGOS_PESO = [
  { valor: 'todos', etiqueta: 'Cualquier peso' },
  { valor: 'ligero', etiqueta: 'Menos de 50 kg', cumple: (kg) => kg !== null && kg < 50 },
  { valor: 'medio', etiqueta: 'De 50 a 80 kg', cumple: (kg) => kg !== null && kg >= 50 && kg <= 80 },
  { valor: 'pesado', etiqueta: 'Más de 80 kg', cumple: (kg) => kg !== null && kg > 80 },
  { valor: 'desconocido', etiqueta: 'Peso desconocido', cumple: (kg) => kg === null },
];

export const RANGOS_ALTURA = [
  { valor: 'todas', etiqueta: 'Cualquier altura' },
  { valor: 'baja', etiqueta: 'Menos de 150 cm', cumple: (cm) => cm !== null && cm < 150 },
  { valor: 'media', etiqueta: 'De 150 a 185 cm', cumple: (cm) => cm !== null && cm >= 150 && cm <= 185 },
  { valor: 'alta', etiqueta: 'Más de 185 cm', cumple: (cm) => cm !== null && cm > 185 },
];

export const GENEROS = {
  male: 'Masculino',
  female: 'Femenino',
  hermaphrodite: 'Hermafrodita',
  'n/a': 'No aplica',
  none: 'Ninguno',
};

export const FILTROS_INICIALES = { genero: 'todos', peso: 'todos', altura: 'todas', orden: 'az' };

export function aplicarFiltros(personajes, filtros) {
  const peso = RANGOS_PESO.find((r) => r.valor === filtros.peso);
  const altura = RANGOS_ALTURA.find((r) => r.valor === filtros.altura);

  const filtrados = personajes.filter(
    (p) =>
      (filtros.genero === 'todos' || p.genero === filtros.genero) &&
      (!peso.cumple || peso.cumple(p.peso)) &&
      (!altura.cumple || altura.cumple(p.altura))
  );

  // Orden alfabético con las reglas del español (sensitivity 'base' ignora tildes y mayúsculas).
  const comparar = (a, b) => a.nombre.localeCompare(b.nombre, 'es', { sensitivity: 'base' });
  return filtrados.sort(filtros.orden === 'za' ? (a, b) => comparar(b, a) : comparar);
}
