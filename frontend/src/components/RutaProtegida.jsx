import { ShieldAlert } from "lucide-react";
import { Link, Navigate, Outlet, useLocation } from "react-router";

import { useAuth } from "../context/AuthContext";
import { Cargando } from "./ui";

export default function RutaProtegida({ roles, permiso, children }) {
  const { usuario, cargando, tienePermiso } = useAuth();
  const ubicacion = useLocation();
  if (cargando) return <Cargando texto="Verificando sesión..." />;
  if (!usuario) {
    const siguiente = encodeURIComponent(ubicacion.pathname + ubicacion.search);
    return <Navigate to={`/login?siguiente=${siguiente}`} replace />;
  }
  const permitido = (!roles || roles.includes(usuario.rol)) && (!permiso || [].concat(permiso).some(tienePermiso));
  if (!permitido) {
    return (
      <div className="mx-auto flex max-w-md flex-col items-center gap-3 py-16 text-center">
        <ShieldAlert className="size-12 text-amber-500" />
        <h1 className="text-xl font-bold">Acceso restringido</h1>
        <p className="text-slate-500">Tu rol ({usuario.rol_nombre}) no tiene permiso para ver esta sección.</p>
        <Link to="/panel" className="font-semibold text-teal-700 hover:underline">
          Ir a mi panel
        </Link>
      </div>
    );
  }
  return children ?? <Outlet />;
}
