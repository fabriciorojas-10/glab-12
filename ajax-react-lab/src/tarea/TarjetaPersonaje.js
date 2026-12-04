import React from 'react';
import { Badge, Card } from 'react-bootstrap';
import { GENEROS } from './filtros';

const iniciales = (nombre) =>
  nombre
    .split(/[\s-]+/)
    .slice(0, 2)
    .map((parte) => parte[0])
    .join('')
    .toUpperCase();

const dato = (valor, unidad) => (valor === null ? 'Desconocido' : `${valor.toLocaleString('es-PE')} ${unidad}`);

function TarjetaPersonaje({ personaje }) {
  return (
    <Card className="archivo-tarjeta h-100">
      <Card.Body>
        <div className="d-flex align-items-center gap-3 mb-3">
          <span className="archivo-avatar" aria-hidden="true">
            {iniciales(personaje.nombre)}
          </span>
          <div className="min-w-0">
            <Card.Title as="h2" className="archivo-nombre">
              {personaje.nombre}
            </Card.Title>
            <Badge bg="" className={`archivo-genero genero-${personaje.genero.replace('/', '')}`}>
              {GENEROS[personaje.genero] ?? personaje.genero}
            </Badge>
          </div>
        </div>
        <dl className="archivo-datos">
          <div>
            <dt>Peso</dt>
            <dd>{dato(personaje.peso, 'kg')}</dd>
          </div>
          <div>
            <dt>Altura</dt>
            <dd>{dato(personaje.altura, 'cm')}</dd>
          </div>
          <div>
            <dt>Nacimiento</dt>
            <dd>{personaje.nacimiento === 'unknown' ? 'Desconocido' : personaje.nacimiento}</dd>
          </div>
          <div>
            <dt>Películas</dt>
            <dd>{personaje.peliculas}</dd>
          </div>
        </dl>
      </Card.Body>
    </Card>
  );
}

export default TarjetaPersonaje;
