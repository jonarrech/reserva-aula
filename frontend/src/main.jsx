import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.min.css';
import './estilos.css';
import { ProveedorSesion, useSesion } from './sesion';
import Barra from './componentes/Barra';
import Inicio from './vistas/Inicio';
import Ingresar from './vistas/Ingresar';
import Espacios from './vistas/Espacios';
import DetalleEspacio from './vistas/DetalleEspacio';
import FormEspacio from './vistas/FormEspacio';
import Reservas from './vistas/Reservas';
import FormReserva from './vistas/FormReserva';

// Protege las vistas que necesitan sesión. El backend vuelve a comprobar los permisos.
function Privada({ admin, children }) {
  const { usuario, esAdmin } = useSesion();
  const { pathname, search } = useLocation();
  if (!usuario) return <Navigate to="/ingresar" state={{ desde: pathname + search }} replace />;
  if (admin && !esAdmin) return <Navigate to="/espacios" replace />;
  return children;
}

function NoEncontrada() {
  return <><h1>Página no encontrada</h1><Link to="/">Volver al inicio</Link></>;
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <ProveedorSesion>
        <Barra />
        <main className="container py-4">
          <Routes>
            <Route path="/" element={<Inicio />} />
            <Route path="/ingresar" element={<Ingresar />} />
            <Route path="/espacios" element={<Espacios />} />
            <Route path="/espacios/nuevo" element={<Privada admin><FormEspacio /></Privada>} />
            <Route path="/espacios/:id" element={<DetalleEspacio />} />
            <Route path="/espacios/:id/editar" element={<Privada admin><FormEspacio /></Privada>} />
            <Route path="/reservas" element={<Privada><Reservas /></Privada>} />
            <Route path="/reservas/nueva" element={<Privada><FormReserva key="nueva" /></Privada>} />
            <Route path="/reservas/:id/editar" element={<Privada><FormReserva /></Privada>} />
            <Route path="*" element={<NoEncontrada />} />
          </Routes>
        </main>
      </ProveedorSesion>
    </BrowserRouter>
  </StrictMode>
);
