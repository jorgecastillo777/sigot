import axios from "axios";

export const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1").replace(/\/$/, "");
const CLAVE_TOKENS = "sigot_tokens";
const SIN_REFRESCO = ["/auth/login/", "/auth/refresh/", "/auth/registro/"];

export const tokens = {
  leer: () => {
    try {
      return JSON.parse(localStorage.getItem(CLAVE_TOKENS));
    } catch {
      return null;
    }
  },
  guardar: (valor) => localStorage.setItem(CLAVE_TOKENS, JSON.stringify(valor)),
  borrar: () => localStorage.removeItem(CLAVE_TOKENS),
};

// timeout amplio: en el plan gratis de Render la API puede tardar ~1 minuto en "despertar"
const api = axios.create({ baseURL: API_URL, timeout: 70000 });

api.interceptors.request.use((config) => {
  const actuales = tokens.leer();
  if (actuales?.access) config.headers.Authorization = `Bearer ${actuales.access}`;
  return config;
});

let refrescoEnCurso = null;

api.interceptors.response.use(
  (respuesta) => respuesta,
  async (error) => {
    const original = error.config;
    const actuales = tokens.leer();
    const puedeRefrescar = original && !original._reintento && !SIN_REFRESCO.some((ruta) => original.url?.includes(ruta));
    if (error.response?.status === 401 && actuales?.refresh && puedeRefrescar) {
      original._reintento = true;
      try {
        refrescoEnCurso ??= axios
          .post(`${API_URL}/auth/refresh/`, { refresh: actuales.refresh })
          .finally(() => (refrescoEnCurso = null));
        const { data } = await refrescoEnCurso;
        tokens.guardar({ access: data.access, refresh: data.refresh || actuales.refresh });
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch {
        tokens.borrar();
        window.dispatchEvent(new Event("sigot:sesion-expirada"));
      }
    }
    return Promise.reject(error);
  },
);

export function mensajeError(error, porDefecto = "Ocurrió un error. Intente de nuevo.") {
  if (axios.isCancel(error)) return null;
  if (!error?.response) {
    return error?.code === "ECONNABORTED"
      ? "El servidor tardó demasiado en responder. Intente de nuevo."
      : "No hay conexión con el servidor. Verifique su internet o intente en un momento.";
  }
  return error.response.data?.detail || porDefecto;
}

function primerMensaje(valor) {
  if (Array.isArray(valor)) return valor.map(primerMensaje).find(Boolean);
  if (valor && typeof valor === "object") return Object.values(valor).map(primerMensaje).find(Boolean);
  return valor || null;
}

/** Convierte {"campo": ["msg"], "empresa": {"nit": ["msg"]}} en {"campo": "msg", "empresa.nit": "msg"} */
export function erroresDeCampos(error) {
  const errores = error?.response?.data?.errores;
  const resultado = {};
  const recorrer = (objeto, prefijo = "") => {
    for (const [clave, valor] of Object.entries(objeto || {})) {
      const nombre = prefijo ? `${prefijo}.${clave}` : clave;
      if (valor && typeof valor === "object" && !Array.isArray(valor)) recorrer(valor, nombre);
      else if (Array.isArray(valor) && valor.some((v) => v && typeof v === "object")) {
        valor.forEach((item, indice) => item && typeof item === "object" && recorrer(item, `${nombre}.${indice}`));
      } else resultado[nombre] = primerMensaje(valor);
    }
  };
  recorrer(errores);
  return resultado;
}

/** Descarga un archivo (PDF/Excel) respetando la autenticación. */
export async function descargarArchivo(url, params, nombrePorDefecto) {
  try {
    const respuesta = await api.get(url, { params, responseType: "blob" });
    const disposicion = respuesta.headers["content-disposition"] || "";
    const nombre = /filename="?([^";]+)"?/.exec(disposicion)?.[1] || nombrePorDefecto;
    const enlace = document.createElement("a");
    enlace.href = URL.createObjectURL(respuesta.data);
    enlace.download = nombre;
    enlace.click();
    setTimeout(() => URL.revokeObjectURL(enlace.href), 1000);
  } catch (error) {
    if (error.response?.data instanceof Blob) {
      try {
        error.response.data = JSON.parse(await error.response.data.text());
      } catch {
        /* respuesta no JSON */
      }
    }
    throw error;
  }
}

export default api;
