import React from 'react';
import { Button, Form, InputGroup, Spinner } from 'react-bootstrap';

// Campo controlado: cada tecla llama a onCambiar y el componente padre programa la petición Ajax.
function BarraBusqueda({ texto, onCambiar, cargando }) {
  return (
    <Form role="search" onSubmit={(e) => e.preventDefault()} className="archivo-busqueda">
      <Form.Label htmlFor="buscar" className="visually-hidden">
        Buscar personaje
      </Form.Label>
      <InputGroup size="lg">
        <InputGroup.Text className="d-none d-sm-flex" aria-hidden="true">⌕</InputGroup.Text>
        <Form.Control
          id="buscar"
          type="text"
          placeholder="Escribe un nombre, por ejemplo «sky» o «dar»"
          value={texto}
          autoComplete="off"
          onChange={(e) => onCambiar(e.target.value)}
        />
        <InputGroup.Text className="archivo-estado" aria-hidden="true">
          {cargando ? <Spinner animation="border" size="sm" /> : '✓'}
        </InputGroup.Text>
        {texto && (
          <Button variant="light" onClick={() => onCambiar('')}>
            Limpiar
          </Button>
        )}
      </InputGroup>
    </Form>
  );
}

export default BarraBusqueda;
