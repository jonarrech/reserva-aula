import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api } from '../api';
import { useDatos } from '../useDatos';
import { Campo, Estado } from '../componentes/Interfaz';

function validar(d) {
  const errores = {};
  if (d.nombre.trim().length < 3) errores.nombre = 'Escribe al menos 3 caracteres';
  if (!Number.isInteger(d.capacidad) || d.capacidad < 1 || d.capacidad > 500) errores.capacidad = 'Escribe un número entre 1 y 500';
  if (d.ubicacion.trim().length < 3) errores.ubicacion = 'Escribe al menos 3 caracteres';
  return errores;
}

function Formulario({ id, inicial }) {
  const navegar = useNavigate();
  const [errores, setErrores] = useState({});
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);

  async function enviar(evento) {
    evento.preventDefault();
    const datos = Object.fromEntries(new FormData(evento.target));
    datos.capacidad = Number(datos.capacidad);
    const nuevos = validar(datos);
    setErrores(nuevos);
    setError('');
    if (Object.keys(nuevos).length) return;
    setEnviando(true);
    try {
      const guardado = await api(id ? `/espacios/${id}` : '/espacios', { metodo: id ? 'PUT' : 'POST', datos });
      navegar(`/espacios/${guardado.id}`);
    } catch (e) {
      setErrores(e.detalles || {});
      setError(e.message);
      setEnviando(false);
    }
  }

  return (
    <form className="card card-body" onSubmit={enviar} noValidate>
      <Estado error={error} />
      <Campo id="nombre" etiqueta="Nombre" maxLength={80} defaultValue={inicial.nombre} error={errores.nombre} />
      <Campo id="tipo" etiqueta="Tipo" defaultValue={inicial.tipo} error={errores.tipo}>
        <option>Sala</option>
        <option>Laboratorio</option>
        <option>Auditorio</option>
      </Campo>
      <Campo id="capacidad" etiqueta="Capacidad" type="number" min="1" max="500" defaultValue={inicial.capacidad} error={errores.capacidad} />
      <Campo id="ubicacion" etiqueta="Ubicación" maxLength={120} defaultValue={inicial.ubicacion} error={errores.ubicacion} />
      <div className="d-flex gap-2">
        <button className="btn btn-primary" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar espacio'}</button>
        <Link className="btn btn-outline-secondary" to={id ? `/espacios/${id}` : '/espacios'}>Cancelar</Link>
      </div>
    </form>
  );
}

function Editar({ id }) {
  const { datos, error } = useDatos(`/espacios/${id}`);
  return datos ? <Formulario id={id} inicial={datos} /> : <Estado error={error} cargando />;
}

export default function FormEspacio() {
  const { id } = useParams();
  return (
    <div className="mx-auto" style={{ maxWidth: 560 }}>
      <h1 className="mb-3">{id ? 'Editar espacio' : 'Nuevo espacio'}</h1>
      {id ? <Editar id={id} /> : <Formulario inicial={{ tipo: 'Sala' }} />}
    </div>
  );
}
