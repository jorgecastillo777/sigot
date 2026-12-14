import axios from "axios";
import { useCallback, useEffect, useState } from "react";

import api, { mensajeError } from "../api/cliente";

/** Carga datos de la API: { datos, cargando, error, recargar }. Cancela la petición anterior si cambian los parámetros. */
export function useApi(url, params) {
  const [estado, setEstado] = useState({ datos: null, cargando: Boolean(url), error: null });
  const [version, setVersion] = useState(0);
  const clave = JSON.stringify(params || {});

  useEffect(() => {
    if (!url) return undefined;
    const control = new AbortController();
    setEstado((anterior) => ({ ...anterior, cargando: true, error: null }));
    api
      .get(url, { params: JSON.parse(clave), signal: control.signal })
      .then(({ data }) => setEstado({ datos: data, cargando: false, error: null }))
      .catch((error) => {
        if (!axios.isCancel(error)) setEstado({ datos: null, cargando: false, error: mensajeError(error) });
      });
    return () => control.abort();
  }, [url, clave, version]);

  const recargar = useCallback(() => setVersion((v) => v + 1), []);
  return { ...estado, recargar };
}
