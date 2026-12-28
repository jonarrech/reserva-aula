// Estado global de la sesión, compartido con React Context.
import { createContext, useContext, useEffect, useState } from 'react';
import { api, guardarSesion, leerSesion } from './api';

const Contexto = createContext(null);
export const useSesion = () => useContext(Contexto);

export function ProveedorSesion({ children }) {
  const [sesion, setSesion] = useState(leerSesion);
  const cambiar = (nueva) => {
    guardarSesion(nueva);
    setSesion(nueva);
  };

  useEffect(() => {
    const vencer = () => cambiar(null);
    window.addEventListener('sesion-vencida', vencer);
    return () => window.removeEventListener('sesion-vencida', vencer);
  }, []);

  const valor = {
    usuario: sesion?.usuario,
    esAdmin: sesion?.usuario.rol === 'admin',
    entrar: async (datos) => cambiar(await api('/auth/login', { metodo: 'POST', datos })),
    salir: () => cambiar(null),
  };
  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}
