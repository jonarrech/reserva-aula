import { useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { api } from '../api';
import { useDatos } from '../useDatos';
import { Campo, Estado } from '../componentes/Interfaz';

const hoy = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Bogota' }).format(new Date());

function validar(d, espacios) {
  const errores = {};
  const espacio = espacios.find((e) => e.id === d.espacio_id);
  if (!espacio) errores.espacio_id = 'Selecciona un espacio';
  if (d.motivo.trim().length < 5) errores.motivo = 'Escribe al menos 5 caracteres';
  if (!d.fecha) errores.fecha = 'Selecciona la fecha';
  else if (d.fecha < hoy()) errores.fecha = 'No puede ser una fecha pasada';
  if (!d.hora_inicio) errores.hora_inicio = 'Selecciona la hora de inicio';
  if (!d.hora_fin) errores.hora_fin = 'Selecciona la hora de fin';
  else if (d.hora_fin <= d.hora_inicio) errores.hora_fin = 'Debe ser posterior a la hora de inicio';
  if (!Number.isInteger(d.asistentes) || d.asistentes < 1) errores.asistentes = 'Escribe cuántas personas asistirán';
  else if (espacio && d.asistentes > espacio.capacidad) errores.asistentes = `La capacidad máxima es ${espacio.capacidad}`;
  return errores;
}

function Formulario({ id, inicial }) {
  const navegar = useNavigate();
  const { datos: espacios, error: errorEspacios } = useDatos('/espacios');
  const [errores, setErrores] = useState({});
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);
  if (!espacios) return <Estado error={errorEspacios} cargando />;

  async function enviar(evento) {
    evento.preventDefault();
    const datos = Object.fromEntries(new FormData(evento.target));
    datos.espacio_id = Number(datos.espacio_id);
    datos.asistentes = Number(datos.asistentes);
    const nuevos = validar(datos, espacios);
    setErrores(nuevos);
    setError('');
    if (Object.keys(nuevos).length) return;
    setEnviando(true);
    try {
      await api(id ? `/reservas/${id}` : '/reservas', { metodo: id ? 'PUT' : 'POST', datos });
      navegar('/reservas');
    } catch (e) {
      setErrores(e.detalles || {});
      setError(e.message);
      setEnviando(false);
    }
  }

  return (
    <form className="card card-body" onSubmit={enviar} noValidate>
      <Estado error={error} />
      <Campo id="espacio_id" etiqueta="Espacio" defaultValue={inicial.espacio_id || ''} error={errores.espacio_id}>
        <option value="">Selecciona un espacio</option>
        {espacios.map((e) => <option key={e.id} value={e.id}>{e.nombre} ({e.capacidad} personas)</option>)}
      </Campo>
      <Campo id="motivo" etiqueta="Motivo" maxLength={150} defaultValue={inicial.motivo} error={errores.motivo} />
      <div className="row">
        <div className="col-12 col-sm-4"><Campo id="fecha" etiqueta="Fecha" type="date" min={hoy()} defaultValue={inicial.fecha} error={errores.fecha} /></div>
        <div className="col-6 col-sm-4"><Campo id="hora_inicio" etiqueta="Desde" type="time" defaultValue={inicial.hora_inicio} error={errores.hora_inicio} /></div>
        <div className="col-6 col-sm-4"><Campo id="hora_fin" etiqueta="Hasta" type="time" defaultValue={inicial.hora_fin} error={errores.hora_fin} /></div>
      </div>
      <Campo id="asistentes" etiqueta="Asistentes" type="number" min="1" defaultValue={inicial.asistentes} error={errores.asistentes} />
      <div className="d-flex gap-2">
        <button className="btn btn-primary" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar reserva'}</button>
        <Link className="btn btn-outline-secondary" to="/reservas">Cancelar</Link>
      </div>
    </form>
  );
}

function Editar({ id }) {
  const { datos, error } = useDatos(`/reservas/${id}`);
  return datos ? <Formulario id={id} inicial={datos} /> : <Estado error={error} cargando />;
}

export default function FormReserva() {
  const { id } = useParams();
  const [parametros] = useSearchParams();
  return (
    <div className="mx-auto" style={{ maxWidth: 640 }}>
      <h1 className="mb-3">{id ? 'Editar reserva' : 'Nueva reserva'}</h1>
      {id ? <Editar id={id} /> : <Formulario inicial={{ espacio_id: parametros.get('espacio') }} />}
    </div>
  );
}
