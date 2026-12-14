import { LayoutDashboard, LogOut, Menu, X } from "lucide-react";
import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router";

import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";

const ENLACES = [
  ["/", "Inicio"],
  ["/destinos", "Destinos"],
  ["/paquetes", "Paquetes"],
  ["/ofertas", "Ofertas"],
  ["/turismo", "Naturaleza"],
];

export default function LayoutPublico() {
  const { usuario, cerrarSesion } = useAuth();
  const [abierto, setAbierto] = useState(false);
  const navegar = useNavigate();
  const salir = async () => {
    navegar("/"); // primero salir de las rutas protegidas para no terminar en /login
    await cerrarSesion();
  };
  const claseEnlace = ({ isActive }) =>
    `rounded-lg px-3 py-2 text-sm font-medium transition ${isActive ? "bg-teal-50 text-teal-800" : "text-slate-600 hover:text-teal-700"}`;

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-40 print:hidden border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4">
          <Logo />
          <nav className="hidden items-center gap-1 md:flex" aria-label="Principal">
            {ENLACES.map(([a, texto]) => (
              <NavLink key={a} to={a} end={a === "/"} className={claseEnlace}>
                {texto}
              </NavLink>
            ))}
          </nav>
          <div className="hidden items-center gap-2 md:flex">
            {usuario ? (
              <>
                <Link to="/panel" className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800">
                  <LayoutDashboard className="size-4" /> Mi panel
                </Link>
                <button onClick={salir} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" title="Cerrar sesión" aria-label="Cerrar sesión">
                  <LogOut className="size-5" />
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="rounded-lg px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100">
                  Iniciar sesión
                </Link>
                <Link to="/registro" className="rounded-lg bg-orange-500 px-4 py-2 text-sm font-medium text-white hover:bg-orange-600">
                  Registrarse
                </Link>
              </>
            )}
          </div>
          <button className="rounded-lg p-2 md:hidden" onClick={() => setAbierto(!abierto)} aria-label="Abrir menú" aria-expanded={abierto}>
            {abierto ? <X /> : <Menu />}
          </button>
        </div>
        {abierto && (
          <nav className="flex flex-col gap-1 border-t border-slate-200 bg-white p-4 md:hidden" onClick={() => setAbierto(false)}>
            {ENLACES.map(([a, texto]) => (
              <NavLink key={a} to={a} end={a === "/"} className={claseEnlace}>
                {texto}
              </NavLink>
            ))}
            <hr className="my-2 border-slate-200" />
            {usuario ? (
              <>
                <NavLink to="/panel" className={claseEnlace}>
                  Mi panel
                </NavLink>
                <button onClick={salir} className="rounded-lg px-3 py-2 text-left text-sm font-medium text-red-600">
                  Cerrar sesión
                </button>
              </>
            ) : (
              <>
                <NavLink to="/login" className={claseEnlace}>
                  Iniciar sesión
                </NavLink>
                <NavLink to="/registro" className={claseEnlace}>
                  Registrarse
                </NavLink>
              </>
            )}
          </nav>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="mt-16 bg-slate-900 text-slate-300 print:hidden">
        <div className="mx-auto grid max-w-7xl gap-8 px-4 py-12 sm:grid-cols-2 lg:grid-cols-4">
          <div className="space-y-3 lg:col-span-2">
            <Logo claro />
            <p className="max-w-md text-sm text-slate-400">
              Sistema Integral de Gestión para Operadores Turísticos: conectamos viajeros con operadores y prestadores locales para descubrir el Valle del Cauca.
            </p>
          </div>
          <div>
            <h2 className="mb-3 font-semibold text-white">Explora</h2>
            <ul className="space-y-2 text-sm">
              {ENLACES.slice(1).map(([a, texto]) => (
                <li key={a}>
                  <Link to={a} className="hover:text-white">
                    {texto}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <h2 className="mb-3 font-semibold text-white">Operadores</h2>
            <ul className="space-y-2 text-sm">
              <li>
                <Link to="/registro?tipo=OPERADOR" className="hover:text-white">
                  Registra tu empresa
                </Link>
              </li>
              <li>
                <Link to="/login" className="hover:text-white">
                  Acceso al panel
                </Link>
              </li>
            </ul>
          </div>
        </div>
        <p className="border-t border-slate-800 py-4 text-center text-xs text-slate-500">
          © {new Date().getFullYear()} SIGOT · Proyecto académico · Pagos procesados por Wompi (ambiente de pruebas)
        </p>
      </footer>
    </div>
  );
}
