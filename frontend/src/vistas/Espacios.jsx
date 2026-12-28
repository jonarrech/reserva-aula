import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useSesion } from '../sesion';
import { useDatos } from '../useDatos';
import { Estado } from '../componentes/Interfaz';

export default function Espacios() {
  const { esAdmin } = useSesion();
  const [tipo, setTipo] = useState('');
  const { datos, error } = useDatos(`/espacios${tipo && `?tipo=${tipo}`}`);
  return (
    <>
      <div className="d-flex flex-wrap align-items-center gap-2 mb-3">
        <h1 className="me-auto mb-0">Espacios</h1>
        <select className="form-select w-auto" aria-label="Filtrar por tipo" value={tipo} onChange={(e) => setTipo(e.target.value)}>
          <option value="">Todos los tipos</option>
          <option>Sala</option>
          <option>Laboratorio</option>
          <option>Auditorio</option>
        </select>
        {esAdmin && <Link className="btn btn-primary" to="/espacios/nuevo">Nuevo espacio</Link>}
      </div>
      <Estado error={error} cargando={!datos} />
      {datos?.length === 0 && <p>No hay espacios de este tipo.</p>}
      <div className="row g-3">
        {datos?.map((e) => (
          <div className="col-12 col-sm-6 col-lg-4" key={e.id}>
            <article className="card h-100"><div className="card-body d-flex flex-column">
              <h2 className="h5">{e.nombre}</h2>
              <p className="text-secondary mb-3">{e.tipo} · {e.capacidad} personas<br />{e.ubicacion}</p>
              <Link className="btn btn-outline-secondary btn-sm mt-auto align-self-start" to={`/espacios/${e.id}`}>
                Ver detalle<span className="visually-hidden"> de {e.nombre}</span>
              </Link>
            </div></article>
          </div>
        ))}
      </div>
    </>
  );
}
