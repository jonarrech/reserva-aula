import { useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import { useSesion } from '../sesion';
import { useDatos } from '../useDatos';
import { Estado, fechaLarga } from '../componentes/Interfaz';

export default function Reservas() {
  const { esAdmin } = useSesion();
  const { datos, error, recargar } = useDatos('/reservas');
  const [fallo, setFallo] = useState('');

  async function eliminar(r) {
    if (!window.confirm(`¿Eliminar la reserva "${r.motivo}"?`)) return;
    setFallo('');
    try {
      await api(`/reservas/${r.id}`, { metodo: 'DELETE' });
    } catch (e) {
      setFallo(e.message);
    }
    recargar();
  }

  return (
    <>
      <div className="d-flex flex-wrap align-items-center gap-2 mb-3">
        <h1 className="me-auto mb-0">{esAdmin ? 'Reservas' : 'Mis reservas'}</h1>
        <Link className="btn btn-primary" to="/reservas/nueva">Nueva reserva</Link>
      </div>
      <Estado error={error || fallo} cargando={!datos} />
      {datos?.length === 0 && <p>Todavía no hay reservas. Crea la primera con “Nueva reserva”.</p>}
      <div className="row g-3">
        {datos?.map((r) => (
          <div className="col-12 col-md-6" key={r.id}>
            <article className="card h-100"><div className="card-body">
              <h2 className="h5">{r.motivo}</h2>
              <p className="mb-1">{r.espacio} · {r.asistentes} asistentes</p>
              <p className="text-secondary">
                {fechaLarga(r.fecha)}, {r.hora_inicio} a {r.hora_fin}
                {esAdmin && <><br />Reservó: {r.usuario}</>}
              </p>
              <div className="d-flex gap-2">
                <Link className="btn btn-sm btn-outline-secondary" to={`/reservas/${r.id}/editar`}>Editar</Link>
                <button className="btn btn-sm btn-outline-danger" onClick={() => eliminar(r)}>Eliminar</button>
              </div>
            </div></article>
          </div>
        ))}
      </div>
    </>
  );
}
