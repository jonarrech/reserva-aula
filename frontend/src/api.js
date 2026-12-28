// Todas las peticiones a la API pasan por aquí
// En Firebase hay que llamar a la API que está en mi computador
const BASE = window.location.hostname === 'localhost' ? '/api' : 'http://localhost:8000/api';

export async function api(ruta, { metodo = 'GET', datos } = {}) {
  const sesion = leerSesion();
  const cabeceras = {};
  if (datos) cabeceras['Content-Type'] = 'application/json';
  if (sesion) cabeceras.Authorization = `Bearer ${sesion.token}`;

  let respuesta;
  try {
    respuesta = await fetch(BASE + ruta, {
      method: metodo,
      headers: cabeceras,
      body: datos && JSON.stringify(datos),
    });
  } catch {
    throw new Error('No hay conexión con la API. Enciéndela con python iniciar.py');
  }
  const cuerpo = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    if (respuesta.status === 401 && sesion) window.dispatchEvent(new Event('sesion-vencida'));
    const error = new Error(cuerpo.error || 'Ocurrió un error inesperado');
    error.detalles = cuerpo.detalles || {};
    throw error;
  }
  return cuerpo;
}

export function leerSesion() {
  try {
    return JSON.parse(sessionStorage.getItem('sesion'));
  } catch {
    return null;
  }
}

export function guardarSesion(sesion) {
  if (sesion) sessionStorage.setItem('sesion', JSON.stringify(sesion));
  else sessionStorage.removeItem('sesion');
}
