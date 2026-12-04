import React from 'react';
import { Button, Col, Form, Row } from 'react-bootstrap';
import { GENEROS, RANGOS_ALTURA, RANGOS_PESO } from './filtros';

// Filtros adicionales. Trabajan sobre los resultados ya recibidos, así que no hacen nuevas peticiones.
function FiltrosPersonajes({ filtros, generos, onCambiar, onLimpiar }) {
  const select = (campo, etiqueta, opciones) => (
    <Col xs={12} sm={6} md>
      <Form.Group controlId={`filtro-${campo}`}>
        <Form.Label>{etiqueta}</Form.Label>
        <Form.Select value={filtros[campo]} onChange={(e) => onCambiar(campo, e.target.value)}>
          {opciones.map((o) => (
            <option key={o.valor} value={o.valor}>
              {o.etiqueta}
            </option>
          ))}
        </Form.Select>
      </Form.Group>
    </Col>
  );

  const opcionesGenero = [
    { valor: 'todos', etiqueta: 'Todos los géneros' },
    ...generos.map((g) => ({ valor: g, etiqueta: GENEROS[g] ?? g })),
  ];

  return (
    <section className="archivo-filtros" aria-label="Filtros">
      <Row className="g-3 align-items-end">
        {select('genero', 'Género', opcionesGenero)}
        {select('peso', 'Peso', RANGOS_PESO)}
        {select('altura', 'Altura', RANGOS_ALTURA)}
        {select('orden', 'Orden', [
          { valor: 'az', etiqueta: 'Alfabético A → Z' },
          { valor: 'za', etiqueta: 'Alfabético Z → A' },
        ])}
        <Col xs={12} md="auto">
          <Button variant="outline-secondary" className="w-100" onClick={onLimpiar}>
            Quitar filtros
          </Button>
        </Col>
      </Row>
    </section>
  );
}

export default FiltrosPersonajes;
