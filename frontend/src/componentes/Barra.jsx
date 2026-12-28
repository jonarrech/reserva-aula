import { Link, NavLink } from 'react-router-dom';
import { useSesion } from '../sesion';

export default function Barra() {
  const { usuario, salir } = useSesion();
  return (
    <header className="barra">
      <nav className="container d-flex flex-wrap align-items-center gap-2 py-2" aria-label="Principal">
        <Link to="/" className="fw-bold fs-5 text-white text-decoration-none me-auto">ReservaAula</Link>
        <div className="d-flex order-3 order-md-2 w-md-auto">
          <NavLink className="nav-link px-2 px-md-3 py-2" to="/" end>Inicio</NavLink>
          <NavLink className="nav-link px-2 px-md-3 py-2" to="/espacios">Espacios</NavLink>
          <NavLink className="nav-link px-2 px-md-3 py-2" to="/reservas">Reservas</NavLink>
        </div>
        <div className="order-2 order-md-3 ms-md-3">
          {usuario ? (
            <button className="btn btn-sm btn-outline-light" onClick={salir}>Cerrar sesión</button>
          ) : (
            <Link className="btn btn-sm btn-light" to="/ingresar">Ingresar</Link>
          )}
        </div>
      </nav>
    </header>
  );
}
