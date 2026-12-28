import { Link } from 'react-router-dom';
import { useSesion } from '../sesion';
import { useDatos } from '../useDatos';
import { Estado } from '../componentes/Interfaz';

function Panel() {
  const { esAdmin } = useSesion();
  const { datos, error } = useDatos('/resumen');
  if (!datos) return <Estado error={error} cargando />;
  const cifras = [
    ['Espacios disponibles', datos.espacios],
    [esAdmin ? 'Próximas reservas' : 'Mis próximas reservas', datos.reservas],
    ['Reservas para hoy', datos.hoy],
  ];
  return (
    <section className="row g-3" aria-label="Resumen">
      {cifras.map(([titulo, valor]) => (
        <div className="col-12 col-sm-4" key={titulo}>
          <div className="card h-100"><div className="card-body">
            <div className="cifra">{valor}</div>
            <div className="text-secondary">{titulo}</div>
          </div></div>
        </div>
      ))}
    </section>
  );
}

export default function Inicio() {
  const { usuario } = useSesion();
  return (
    <>
      <h1>{usuario ? `Hola, ${usuario.nombre}` : 'Reserva salas y laboratorios'}</h1>
      <p className="text-secondary">Consulta los espacios, revisa sus horarios ocupados y aparta el tuyo.</p>
      {usuario && <Panel />}
      <div className="d-flex flex-wrap gap-2 mt-4">
        <Link className="btn btn-primary" to={usuario ? '/reservas/nueva' : '/ingresar'}>
          {usuario ? 'Nueva reserva' : 'Ingresar para reservar'}
        </Link>
        <Link className="btn btn-outline-secondary" to="/espacios">Ver espacios</Link>
      </div>
    </>
  );
}
