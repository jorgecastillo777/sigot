import { AlertTriangle, CalendarCheck, Compass, DollarSign, GraduationCap, Luggage, PieChart as Pie_, Users } from "lucide-react";
import { Link, useLocation } from "react-router";
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { Alerta, EstadoCarga, Insignia, Tarjeta, Titulo, Vacio } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { dinero, fecha } from "../../utils/formato";

const COLORES = ["#f59e0b", "#0ea5e9", "#10b981", "#64748b", "#ef4444"];
const compacto = new Intl.NumberFormat("es-CO", { notation: "compact", maximumFractionDigits: 1 });

function Indicador({ icono: Icono, titulo, valor, color = "bg-teal-50 text-teal-700" }) {
  return (
    <Tarjeta className="flex items-center gap-4">
      <span className={`flex size-12 items-center justify-center rounded-xl ${color}`}><Icono className="size-6" /></span>
      <div>
        <p className="text-sm text-slate-500">{titulo}</p>
        <p className="text-2xl font-extrabold text-slate-800">{valor}</p>
      </div>
    </Tarjeta>
  );
}

function PanelGestion() {
  const { esAdmin } = useAuth();
  const { datos, cargando, error, recargar } = useApi("/reportes/dashboard/");
  return (
    <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
      {datos && (
        <div className="space-y-6">
          {esAdmin && datos.operadores_pendientes > 0 && (
            <Alerta tipo="aviso">
              Hay {datos.operadores_pendientes} operador(es) esperando aprobación.{" "}
              <Link to="/panel/gestion/operadores" className="font-semibold underline">Revisar</Link>
            </Alerta>
          )}
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <Indicador icono={CalendarCheck} titulo="Reservas este mes" valor={datos.reservas_mes} />
            <Indicador icono={DollarSign} titulo="Ingresos del mes" valor={dinero(datos.ingresos_mes)} color="bg-emerald-50 text-emerald-700" />
            <Indicador icono={AlertTriangle} titulo="Reservas pendientes" valor={datos.reservas_pendientes} color="bg-amber-50 text-amber-700" />
            <Indicador icono={Users} titulo="Ocupación próximas salidas" valor={`${datos.ocupacion_proximas_salidas}%`} color="bg-sky-50 text-sky-700" />
          </div>
          <div className="grid gap-6 xl:grid-cols-3">
            <Tarjeta className="xl:col-span-2">
              <h2 className="mb-4 font-semibold text-slate-800">Ingresos y reservas (últimos 12 meses)</h2>
              <div className="h-72">
                <ResponsiveContainer>
                  <BarChart data={datos.tendencia_mensual}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="mes" tick={{ fontSize: 12 }} />
                    <YAxis yAxisId="izq" tickFormatter={(v) => `$${compacto.format(v)}`} tick={{ fontSize: 12 }} />
                    <YAxis yAxisId="der" orientation="right" allowDecimals={false} tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(valor, nombre) => (nombre === "Ingresos" ? dinero(valor) : valor)} />
                    <Legend />
                    <Bar yAxisId="izq" dataKey="ingresos" name="Ingresos" fill="#0f766e" radius={[4, 4, 0, 0]} />
                    <Bar yAxisId="der" dataKey="reservas" name="Reservas" fill="#f97316" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Tarjeta>
            <Tarjeta>
              <h2 className="mb-4 flex items-center gap-2 font-semibold text-slate-800"><Pie_ className="size-4" /> Reservas por estado</h2>
              <div className="h-72">
                <ResponsiveContainer>
                  <PieChart>
                    <Pie data={datos.reservas_por_estado.filter((e) => e.total > 0)} dataKey="total" nameKey="estado" innerRadius={55} outerRadius={90} paddingAngle={2}>
                      {datos.reservas_por_estado.filter((e) => e.total > 0).map((e, i) => <Cell key={e.estado} fill={COLORES[i % COLORES.length]} />)}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </Tarjeta>
          </div>
          <Tarjeta>
            <h2 className="mb-3 font-semibold text-slate-800">Paquetes más vendidos</h2>
            {datos.top_paquetes.length ? (
              <table className="w-full text-sm">
                <thead className="text-left text-xs uppercase text-slate-500"><tr><th className="py-2">Paquete</th><th>Viajeros</th><th className="text-right">Ingresos</th></tr></thead>
                <tbody className="divide-y divide-slate-100">
                  {datos.top_paquetes.map((p) => (
                    <tr key={p.paquete}><td className="py-2 font-medium">{p.paquete}</td><td>{p.personas}</td><td className="text-right">{dinero(p.ingresos)}</td></tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p className="text-sm text-slate-500">Aún no hay ventas registradas.</p>
            )}
          </Tarjeta>
        </div>
      )}
    </EstadoCarga>
  );
}

function PanelCliente() {
  const { datos, cargando, error } = useApi("/reservas/", { page_size: 5, ordering: "salida__fecha_salida", salida_desde: new Date().toLocaleDateString("en-CA") });
  const proximas = (datos?.results || []).filter((r) => r.estado !== "CANCELADA");
  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <Tarjeta className="lg:col-span-2">
        <h2 className="mb-3 font-semibold text-slate-800">Tus próximos viajes</h2>
        <EstadoCarga cargando={cargando} error={error}>
          {proximas.length ? (
            <ul className="divide-y divide-slate-100">
              {proximas.map((r) => (
                <li key={r.id}>
                  <Link to={`/panel/reservas/${r.id}`} className="flex items-center justify-between gap-3 py-3 hover:text-teal-700">
                    <div>
                      <p className="font-semibold">{r.paquete_nombre}</p>
                      <p className="text-sm text-slate-500">Salida {fecha(r.fecha_salida)} · {r.num_personas} viajero(s) · {r.codigo}</p>
                    </div>
                    <Insignia valor={r.estado} texto={r.estado_display} />
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <Vacio titulo="No tienes viajes próximos" texto="Explora nuestros paquetes y reserva tu próxima aventura.">
              <Link to="/paquetes" className="mt-2 rounded-lg bg-orange-500 px-4 py-2 font-medium text-white hover:bg-orange-600">Ver paquetes</Link>
            </Vacio>
          )}
        </EstadoCarga>
      </Tarjeta>
      <div className="space-y-4">
        <Link to="/paquetes" className="flex items-center gap-3 rounded-2xl bg-teal-700 p-5 text-white hover:bg-teal-800"><Compass className="size-6" /> Explorar paquetes</Link>
        <Link to="/panel/reservas" className="flex items-center gap-3 rounded-2xl bg-white p-5 ring-1 ring-slate-200 hover:ring-teal-500"><Luggage className="size-6 text-teal-700" /> Historial de reservas</Link>
        <Link to="/panel/capacitaciones" className="flex items-center gap-3 rounded-2xl bg-white p-5 ring-1 ring-slate-200 hover:ring-teal-500"><GraduationCap className="size-6 text-teal-700" /> Capacitaciones para viajeros</Link>
      </div>
    </div>
  );
}

export default function Resumen() {
  const { usuario, tienePermiso } = useAuth();
  const { state } = useLocation();
  return (
    <div>
      <Titulo titulo={`Hola, ${usuario.first_name}`} subtitulo={tienePermiso("reportes.ver") ? "Así va tu operación" : "Bienvenido a tu panel de viajero"} />
      {state?.bienvenida && <Alerta tipo="exito" className="mb-4">¡Tu cuenta fue creada! Te enviamos un correo de bienvenida.</Alerta>}
      {usuario.operador && !usuario.operador.aprobado && (
        <Alerta tipo="aviso" className="mb-4">Tu empresa está pendiente de aprobación por un administrador. Mientras tanto puedes preparar tus paquetes como borrador.</Alerta>
      )}
      {tienePermiso("reportes.ver") ? <PanelGestion /> : <PanelCliente />}
    </div>
  );
}
