// Piezas pequeñas que se repiten en varias vistas.
export function Estado({ error, cargando }) {
  if (error) return <div className="alert alert-danger" role="alert">{error}</div>;
  if (cargando) return <p className="text-secondary" role="status">Cargando…</p>;
  return null;
}

export function Campo({ id, etiqueta, error, children, ...props }) {
  const clase = `${children ? 'form-select' : 'form-control'} ${error ? 'is-invalid' : ''}`;
  const comunes = { id, name: id, className: clase, 'aria-invalid': !!error, 'aria-describedby': `${id}-error`, ...props };
  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={id}>{etiqueta}</label>
      {children ? <select {...comunes}>{children}</select> : <input {...comunes} />}
      <div className="invalid-feedback" id={`${id}-error`}>{error}</div>
    </div>
  );
}

export const fechaLarga = (fecha) =>
  new Date(`${fecha}T00:00:00`).toLocaleDateString('es-CO', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
