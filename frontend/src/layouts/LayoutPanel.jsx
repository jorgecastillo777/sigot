import { BarChart3, CalendarCheck, GraduationCap, Home, LayoutDashboard, Leaf, LogOut, Menu, ShieldCheck, UserCircle, X } from "lucide-react";
import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router";

import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";
import { RECURSOS } from "../pages/panel/recursos";

export default function LayoutPanel() {
  const { usuario, tienePermiso, cerrarSesion } = useAuth();
  const [abierto, setAbierto] = useState(false);
  const navegar = useNavigate();

  const principal = [
    { a: "/panel", texto: "Resumen", icono: LayoutDashboard, fin: true },
    {
      a: "/panel/reservas",
      texto: usuario.rol === "CLIENTE" ? "Mis reservas" : "Reservas",
      icono: CalendarCheck,
      visible: tienePermiso("reservas.crear") || tienePermiso("reservas.gestionar"),
    },
    {
      a: "/panel/capacitaciones",
      texto: "Capacitaciones",
      icono: GraduationCap,
      visible: tienePermiso("capacitaciones.inscribirse") || tienePermiso("capacitaciones.gestionar"),
    },
    { a: "/panel/reportes", texto: "Reportes", icono: BarChart3, visible: tienePermiso("reportes.ver") },
    { a: "/panel/roles", texto: "Roles y permisos", icono: ShieldCheck, visible: tienePermiso("usuarios.gestionar") },
    {
      a: "/panel/turismo",
      texto: "Turismo de naturaleza",
      icono: Leaf,
      visible: tienePermiso("turismo.gestionar") || tienePermiso("turismo.catalogos"),
    },
  ].filter((item) => item.visible !== false);
  const gestion = Object.values(RECURSOS).filter((r) => !r.oculto && tienePermiso(r.permiso) && (!r.roles || r.roles.includes(usuario.rol)));

  const claseEnlace = ({ isActive }) =>
    `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
      isActive ? "bg-teal-700 text-white shadow-sm" : "text-slate-600 hover:bg-slate-100"
    }`;
  const salir = async () => {
    navegar("/"); // primero salir de las rutas protegidas para no terminar en /login
    await cerrarSesion();
  };

  const menu = (
    <nav className="flex flex-1 flex-col gap-1 overflow-y-auto p-3" onClick={() => setAbierto(false)} aria-label="Panel">
      {principal.map(({ a, texto, icono: Icono, fin }) => (
        <NavLink key={a} to={a} end={fin} className={claseEnlace}>
          <Icono className="size-4" /> {texto}
        </NavLink>
      ))}
      {gestion.length > 0 && <p className="mb-1 mt-4 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">Gestión</p>}
      {gestion.map(({ clave, titulo, icono: Icono }) => (
        <NavLink key={clave} to={`/panel/gestion/${clave}`} className={claseEnlace}>
          <Icono className="size-4" /> {titulo}
        </NavLink>
      ))}
      <p className="mb-1 mt-4 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">Cuenta</p>
      <NavLink to="/panel/perfil" className={claseEnlace}>
        <UserCircle className="size-4" /> Mi perfil
      </NavLink>
      <NavLink to="/" className={claseEnlace}>
        <Home className="size-4" /> Ir al sitio
      </NavLink>
      <button onClick={salir} className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50">
        <LogOut className="size-4" /> Cerrar sesión
      </button>
    </nav>
  );

  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 hidden h-screen w-64 print:!hidden shrink-0 flex-col border-r border-slate-200 bg-white lg:flex">
        <div className="border-b border-slate-200 p-4">
          <Logo />
        </div>
        {menu}
      </aside>
      {abierto && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="flex w-72 flex-col bg-white shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-200 p-4">
              <Logo />
              <button onClick={() => setAbierto(false)} aria-label="Cerrar menú">
                <X />
              </button>
            </div>
            {menu}
          </div>
          <div className="flex-1 bg-slate-900/40" onClick={() => setAbierto(false)} />
        </div>
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 print:hidden items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur">
          <button className="rounded-lg p-2 lg:hidden" onClick={() => setAbierto(true)} aria-label="Abrir menú">
            <Menu />
          </button>
          <div className="ml-auto flex items-center gap-3 text-right">
            <div>
              <p className="text-sm font-semibold text-slate-800">{usuario.nombre_completo}</p>
              <p className="text-xs text-slate-500">
                {usuario.rol_nombre}
                {usuario.operador ? ` · ${usuario.operador.razon_social}` : ""}
              </p>
            </div>
            <span className="flex size-9 items-center justify-center rounded-full bg-teal-100 font-bold text-teal-800">
              {usuario.first_name?.[0]}
              {usuario.last_name?.[0]}
            </span>
          </div>
        </header>
        <main className="mx-auto w-full max-w-7xl flex-1 p-4 pb-24 sm:p-6 sm:pb-24 print:max-w-none print:p-0">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
