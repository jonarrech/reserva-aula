import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api } from '../api';
import { useSesion } from '../sesion';
import { useDatos } from '../useDatos';
import { Estado, fechaLarga } from '../componentes/Interfaz';

export default function DetalleEspacio() {
  const { id } = useParams();
  const { esAdmin } = useSesion();
  const navegar = useNavigate();
  const [fallo, setFallo] = useState('');
  const { datos: e, error } = useDatos(`/espacios/${id}`);

  async function eliminar() {
    if (!window.confirm(`¿Eliminar ${e.nombre}?`)) return;
    try {
      await api(`/espacios/${id}`, { metodo: 'DELETE' });
      navegar('/espacios');
    } catch (err) {
      setFallo(err.message);
    }
  }

  if (!e) return <Estado error={error} cargando />;
  return (
    <>
      <Link to="/espacios">Volver a espacios</Link>
      <h1 className="mt-2">{e.nombre}</h1>
      <p className="text-secondary">{e.tipo} · {e.capacidad} personas · {e.ubicacion}</p>
      <Estado error={fallo} />
      <div className="d-flex flex-wrap gap-2 mb-4">
        <Link className="btn btn-primary" to={`/reservas/nueva?espacio=${e.id}`}>Reservar</Link>
        {esAdmin && <Link className="btn btn-outline-secondary" to={`/espacios/${e.id}/editar`}>Editar</Link>}
        {esAdmin && <button className="btn btn-outline-danger" onClick={eliminar}>Eliminar</button>}
      </div>
      <h2 className="h5">Horarios ocupados</h2>
      {e.ocupacion.length === 0 ? (
        <p>No tiene reservas próximas.</p>
      ) : (
        <ul className="list-group">
          {e.ocupacion.map((o) => (
            <li className="list-group-item d-flex justify-content-between" key={o.fecha + o.hora_inicio}>
              <span>{fechaLarga(o.fecha)}</span>
              <span>{o.hora_inicio} a {o.hora_fin}</span>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
