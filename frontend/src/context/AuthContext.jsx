import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import api, { tokens } from "../api/cliente";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [cargando, setCargando] = useState(true);

  const cargarPerfil = useCallback(async () => {
    if (!tokens.leer()) {
      setUsuario(null);
      setCargando(false);
      return null;
    }
    try {
      const { data } = await api.get("/auth/perfil/");
      setUsuario(data);
      return data;
    } catch (error) {
      if (error.response?.status === 401) tokens.borrar();
      setUsuario(null);
      return null;
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    cargarPerfil();
    const expirada = () => setUsuario(null);
    window.addEventListener("sigot:sesion-expirada", expirada);
    return () => window.removeEventListener("sigot:sesion-expirada", expirada);
  }, [cargarPerfil]);

  const valor = useMemo(() => {
    const guardarSesion = (data) => {
      tokens.guardar({ access: data.access, refresh: data.refresh });
      setUsuario(data.usuario);
      return data.usuario;
    };
    return {
      usuario,
      cargando,
      setUsuario,
      cargarPerfil,
      iniciarSesion: async (email, password) => guardarSesion((await api.post("/auth/login/", { email, password })).data),
      registrarse: async (datos) => guardarSesion((await api.post("/auth/registro/", datos)).data),
      cerrarSesion: async () => {
        const actuales = tokens.leer();
        try {
          if (actuales?.refresh) await api.post("/auth/logout/", { refresh: actuales.refresh });
        } catch {
          /* el token ya no era válido */
        }
        tokens.borrar();
        setUsuario(null);
      },
      tienePermiso: (permiso) => usuario?.rol === "ADMIN" || Boolean(usuario?.permisos?.includes(permiso)),
      esAdmin: usuario?.rol === "ADMIN",
      esOperador: usuario?.rol === "OPERADOR",
      esCliente: usuario?.rol === "CLIENTE",
    };
  }, [usuario, cargando, cargarPerfil]);

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
