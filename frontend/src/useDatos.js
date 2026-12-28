// Trae datos de la API y avisa si está cargando o si hubo un error
import { useCallback, useEffect, useState } from 'react';
import { api } from './api';

export function useDatos(ruta) {
  const [estado, setEstado] = useState({ datos: null, error: '' });
  const cargar = useCallback(() => {
    let vigente = true;
    api(ruta)
      .then((datos) => vigente && setEstado({ datos, error: '' }))
      .catch((e) => vigente && setEstado({ datos: null, error: e.message }));
    return () => {
      vigente = false;
    };
  }, [ruta]);
  useEffect(cargar, [cargar]);
  return { ...estado, recargar: cargar };
}
