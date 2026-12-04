// Componente principal de la tarea: búsqueda Ajax en tiempo real, filtros y orden alfabético.
import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Alert, Button, Col, Container, Row } from 'react-bootstrap';
import BarraBusqueda from './BarraBusqueda';
import FiltrosPersonajes from './FiltrosPersonajes';
import TarjetaPersonaje from './TarjetaPersonaje';
import { buscarPersonajes } from './swapi';
import { aplicarFiltros, FILTROS_INICIALES } from './filtros';
import '@fontsource-variable/inter';
import '@fontsource-variable/sora';
import './archivo.css';

const ESPERA_MS = 350;

function BuscadorPersonajes() {
  const [texto, setTexto] = useState('');
  const [resultado, setResultado] = useState({ personajes: [], total: 0, paginas: 0, milisegundos: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [filtros, setFiltros] = useState(FILTROS_INICIALES);
  const [intento, setIntento] = useState(0);

  // Cada vez que cambia el texto se programa una petición. Si la persona sigue escribiendo
  // antes de 350 ms, la limpieza cancela el temporizador y aborta la petición anterior.
  useEffect(() => {
    const controlador = new AbortController();
    setCargando(true);
    setError(null);

    const temporizador = setTimeout(() => {
      buscarPersonajes(texto.trim(), controlador.signal)
        .then((datos) => {
          setResultado(datos);
          setCargando(false);
        })
        .catch((err) => {
          if (axios.isCancel(err)) return;
          setError('No se pudo conectar con SWAPI. Revisa tu conexión e inténtalo de nuevo.');
          setCargando(false);
        });
    }, ESPERA_MS);

    return () => {
      clearTimeout(temporizador);
      controlador.abort();
    };
  }, [texto, intento]);

  const visibles = aplicarFiltros(resultado.personajes, filtros);
  const generos = [...new Set(resultado.personajes.map((p) => p.genero))];

  return (
    <div className="archivo">
      <header className="archivo-cabecera">
        <Container>
          <p className="archivo-sello">SWAPI · Ajax con Axios</p>
          <h1>Archivo de personajes</h1>
          <p className="archivo-lema">Escribe un nombre y la consulta a SWAPI sale sola; los resultados se muestran en orden alfabético.</p>
          <BarraBusqueda texto={texto} onCambiar={setTexto} cargando={cargando} />
        </Container>
      </header>

      <Container className="py-4">
        <FiltrosPersonajes
          filtros={filtros}
          generos={generos}
          onCambiar={(campo, valor) => setFiltros({ ...filtros, [campo]: valor })}
          onLimpiar={() => setFiltros(FILTROS_INICIALES)}
        />

        <div className="archivo-resumen" aria-live="polite">
          {cargando ? (
            <span>Consultando SWAPI…</span>
          ) : error ? null : (
            <>
              <strong>{visibles.length}</strong> de {resultado.total} personajes
              {texto.trim() && <> para «{texto.trim()}»</>}
              <span className="archivo-peticion">
                GET /people/?search={texto.trim()} · {resultado.paginas} {resultado.paginas === 1 ? 'página' : 'páginas'} ·{' '}
                {resultado.milisegundos} ms
              </span>
            </>
          )}
        </div>

        {error && (
          <Alert variant="danger" className="d-flex justify-content-between align-items-center">
            {error}
            <Button variant="outline-danger" size="sm" onClick={() => setIntento(intento + 1)}>
              Reintentar
            </Button>
          </Alert>
        )}

        {!cargando && !error && visibles.length === 0 && (
          <div className="archivo-vacio">
            <p className="mb-1 fw-semibold">Sin coincidencias</p>
            <p className="mb-0">Prueba con otro nombre o quita alguno de los filtros.</p>
          </div>
        )}

        <Row className={`g-3 ${cargando ? 'archivo-atenuado' : ''}`}>
          {visibles.map((personaje) => (
            <Col key={personaje.id} xs={12} sm={6} lg={4} xl={3}>
              <TarjetaPersonaje personaje={personaje} />
            </Col>
          ))}
        </Row>
      </Container>
    </div>
  );
}

export default BuscadorPersonajes;
