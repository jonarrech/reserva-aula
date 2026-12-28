// Único punto de comunicación con el backend.
// En el computador la API está en el mismo sitio; desde Firebase se llama a la API local.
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
