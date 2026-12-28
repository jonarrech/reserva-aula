import { useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useSesion } from '../sesion';
import { Campo, Estado } from '../componentes/Interfaz';

export default function Ingresar() {
  const { usuario, entrar } = useSesion();
  const { state } = useLocation();
  const [errores, setErrores] = useState({});
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);
  if (usuario) return <Navigate to={state?.desde || '/'} replace />;

  async function enviar(evento) {
    evento.preventDefault();
    const { correo, clave } = Object.fromEntries(new FormData(evento.target));
    const nuevos = {};
    if (!/^\S+@\S+\.\S+$/.test(correo.trim())) nuevos.correo = 'Escribe un correo válido';
    if (!clave) nuevos.clave = 'Escribe tu contraseña';
    setErrores(nuevos);
    setError('');
    if (Object.keys(nuevos).length) return;
    setEnviando(true);
    try {
      await entrar({ correo, clave });
    } catch (e) {
      setError(e.message);
      setEnviando(false);
    }
  }

  return (
    <div className="mx-auto" style={{ maxWidth: 400 }}>
      <h1 className="mb-3">Ingresar</h1>
      <Estado error={error} />
      <form className="card card-body" onSubmit={enviar} noValidate>
        <Campo id="correo" etiqueta="Correo" type="email" autoComplete="username" error={errores.correo} />
        <Campo id="clave" etiqueta="Contraseña" type="password" autoComplete="current-password" error={errores.clave} />
        <button className="btn btn-primary" disabled={enviando}>{enviando ? 'Ingresando…' : 'Ingresar'}</button>
      </form>
    </div>
  );
}
