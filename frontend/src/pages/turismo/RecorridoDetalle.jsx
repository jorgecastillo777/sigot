import { ArrowLeft, Calculator, CheckCircle2, Clock, Flag, MapPin, Mountain, Phone, ShieldCheck, Sparkles, Users } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";

import api from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta } from "../../components/ui";
import { useApi } from "../../hooks/useApi";
import { useFormulario } from "../../hooks/useFormulario";
import { dinero, duracion, hora } from "../../utils/formato";
import { numeroEntre, requerido } from "../../utils/validacion";

function Lista({ titulo, elementos, detalle = (x) => x.detalle }) {
  if (!elementos?.length) return null;
  return (
    <div>
      <h3 className="mb-1 text-sm font-semibold uppercase tracking-wide text-slate-500">{titulo}</h3>
      <ul className="space-y-1 text-sm text-slate-700">
        {elementos.map((x) => (
          <li key={x.id} className="flex gap-2">
            <CheckCircle2 className="mt-0.5 size-4 shrink-0 text-emerald-600" />
            <span>{x.nombre}{detalle(x) ? <span className="text-slate-500"> · {detalle(x)}</span> : null}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Cotizador: valida el tamaño del grupo y consulta la tarifa vigente en la API. */
function Cotizador({ id, minimo, maximo }) {
  const [resultado, setResultado] = useState(null);
  const min = minimo || 1;
  const max = maximo || 100;
  const f = useFormulario({ visitantes: String(min) }, {
    visitantes: [requerido("Indique cuántas personas viajan."), numeroEntre(min, max, `El grupo debe ser de ${min} a ${max} personas.`), (v) => (!Number.isInteger(Number(v)) ? "Use un número entero." : null)],
  });
  const cotizar = f.enviar(async ({ visitantes }) => {
    setResultado(null);
    const { data } = await api.get(`/turismo/recorridos/${id}/cotizar/`, { params: { visitantes } });
    setResultado(data);
  });
  return (
    <Tarjeta className="sticky top-20">
      <h2 className="mb-3 flex items-center gap-2 text-lg font-bold text-slate-800"><Calculator className="size-5 text-teal-700" /> Cotiza tu grupo</h2>
      <form noValidate onSubmit={cotizar} className="space-y-3">
        <Campo {...f.campo("visitantes")} type="number" min={min} max={max} etiqueta="Número de visitantes" ayuda={`Grupos de ${min} a ${max} personas.`} required />
        {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
        <Boton type="submit" cargando={f.enviando} className="w-full">Calcular precio</Boton>
      </form>
      {resultado && (
        <dl className="mt-4 space-y-1 border-t border-slate-200 pt-3 text-sm">
          <div className="flex justify-between"><dt className="text-slate-500">Valor por persona</dt><dd className="font-medium">{dinero(resultado.valor_por_persona)}</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Visitantes</dt><dd className="font-medium">{resultado.visitantes}</dd></div>
          <div className="flex justify-between text-base"><dt className="font-semibold">Total</dt><dd className="font-extrabold text-slate-800">{dinero(resultado.total)}</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Anticipo ({resultado.porcentaje_anticipo}%)</dt><dd className="font-medium text-teal-700">{dinero(resultado.anticipo)}</dd></div>
          <p className="pt-1 text-xs text-slate-500">Tarifa vigente para grupos de este tamaño. Para reservar, contacte al prestador por los canales de abajo.</p>
        </dl>
      )}
    </Tarjeta>
  );
}

export default function RecorridoDetalle() {
  const { id } = useParams();
  const { datos, cargando, error, recargar } = useApi(`/turismo/recorridos/${id}/ficha/`);
  const lider = datos?.recorrido?.prestador_lider;
  const canales = useApi(lider ? "/turismo/canales-contacto/" : null, { prestador: lider, page_size: 20 });

  const r = datos?.recorrido;
  const u = datos?.ubicacion;
  const c = datos?.caracterizacion;
  const cc = datos?.condicion_comercial;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <Link to="/turismo" className="mb-4 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline">
        <ArrowLeft className="size-4" /> Todos los recorridos
      </Link>
      <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
        {r && (
          <div className="grid gap-8 lg:grid-cols-[1fr_22rem]">
            <article className="space-y-8">
              <header>
                <p className="text-sm font-semibold text-emerald-700">{r.modalidad_nombre} · {r.prestador_lider_nombre}</p>
                <h1 className="text-3xl font-extrabold text-slate-800">{r.nombre_comercial}</h1>
                {r.eslogan && <p className="mt-1 text-lg italic text-slate-500">{r.eslogan}</p>}
                <div className="mt-4 flex flex-wrap gap-4 text-sm text-slate-600">
                  {c?.duracion_minutos && <span className="flex items-center gap-1"><Clock className="size-4 text-teal-600" /> {duracion(c.duracion_minutos)}</span>}
                  {c?.distancia_km && <span className="flex items-center gap-1"><Flag className="size-4 text-teal-600" /> {c.distancia_km} km</span>}
                  {c?.nivel_dificultad_nombre && <span className="flex items-center gap-1"><Mountain className="size-4 text-teal-600" /> {c.nivel_dificultad_nombre}</span>}
                  {c?.cantidad_maxima_visitantes && <span className="flex items-center gap-1"><Users className="size-4 text-teal-600" /> {c.cantidad_minima_visitantes || 1} a {c.cantidad_maxima_visitantes} personas</span>}
                </div>
              </header>

              {r.descripcion_experiencia && <p className="whitespace-pre-line leading-relaxed text-slate-700">{r.descripcion_experiencia}</p>}

              {datos.momentos_destacados?.length > 0 && (
                <section>
                  <h2 className="mb-3 flex items-center gap-2 text-xl font-bold text-slate-800"><Sparkles className="size-5 text-orange-500" /> Momentos destacados</h2>
                  <ol className="grid gap-3 md:grid-cols-3">
                    {[...datos.momentos_destacados].sort((a, b) => a.numero_orden - b.numero_orden).map((m) => (
                      <li key={m.id} className="rounded-xl bg-orange-50 p-4 text-sm text-slate-700 ring-1 ring-orange-100">{m.descripcion}</li>
                    ))}
                  </ol>
                </section>
              )}

              {datos.estaciones?.length > 0 && (
                <section>
                  <h2 className="mb-3 text-xl font-bold text-slate-800">Guion del recorrido</h2>
                  <ol className="relative space-y-4 border-l-2 border-emerald-200 pl-6">
                    {[...datos.estaciones].sort((a, b) => a.numero_orden - b.numero_orden).map((e) => (
                      <li key={e.id}>
                        <span className="absolute -left-[9px] mt-1.5 size-4 rounded-full border-2 border-white bg-emerald-600" />
                        <p className="font-semibold text-slate-800">{e.numero_orden}. {e.nombre} <span className="text-xs font-normal text-slate-500">({e.tipo_nombre}{e.minuto_inicio != null ? ` · min ${e.minuto_inicio}–${e.minuto_fin ?? ""}` : ""})</span></p>
                        {e.sector_lugar && <p className="text-sm text-slate-500">{e.sector_lugar}</p>}
                        {e.tema_guion && <p className="mt-1 text-sm text-slate-700">{e.tema_guion}</p>}
                      </li>
                    ))}
                  </ol>
                </section>
              )}

              <section className="grid gap-6 md:grid-cols-2">
                <Lista titulo="Ejes temáticos" elementos={datos.ejes_tematicos} />
                <Lista titulo="Servicios incluidos" elementos={datos.servicios_incluidos} />
                <Lista titulo="Ideal para" elementos={datos.publicos_objetivo} />
                <Lista titulo="Temporadas" elementos={datos.temporadas} />
                <Lista titulo="Cómo llegar" elementos={datos.accesos_viales} />
                <Lista titulo="Equipamiento" elementos={datos.equipamiento} />
                <Lista titulo="Equipo humano" elementos={datos.talento_humano} detalle={(x) => `${x.cantidad_personas} persona${x.cantidad_personas === 1 ? "" : "s"}`} />
                <Lista titulo="Prestadores aliados" elementos={datos.aliados} detalle={(x) => x.rol_servicio} />
                <Lista titulo="Buenas prácticas sostenibles" elementos={datos.sostenibilidad?.filter((s) => s.esta_cumplido)} />
              </section>

              {(u || c || cc) && (
                <section className="grid gap-4 md:grid-cols-2">
                  {u && (
                    <Tarjeta>
                      <h3 className="mb-2 flex items-center gap-2 font-semibold text-slate-800"><MapPin className="size-4 text-teal-700" /> Ubicación</h3>
                      <p className="text-sm text-slate-600">{u.ecosistema_sector}</p>
                      {u.punto_encuentro && <p className="text-sm text-slate-600">Encuentro: {u.punto_encuentro}</p>}
                      {u.latitud_inicio && u.longitud_inicio && (
                        <a href={`https://www.openstreetmap.org/?mlat=${u.latitud_inicio}&mlon=${u.longitud_inicio}#map=15/${u.latitud_inicio}/${u.longitud_inicio}`} target="_blank" rel="noreferrer" className="mt-1 inline-block text-sm font-medium text-teal-700 hover:underline">Ver en el mapa</a>
                      )}
                    </Tarjeta>
                  )}
                  {c && (
                    <Tarjeta>
                      <h3 className="mb-2 font-semibold text-slate-800">Antes de ir</h3>
                      {c.hora_inicio_recomendada && <p className="text-sm text-slate-600">Horario sugerido: {hora(c.hora_inicio_recomendada)}{c.hora_fin_recomendada ? ` a ${hora(c.hora_fin_recomendada)}` : ""}</p>}
                      {c.edad_minima_anios != null && <p className="text-sm text-slate-600">Edad mínima: {c.edad_minima_anios} años</p>}
                      {c.indumentaria_obligatoria && <p className="text-sm text-slate-600">Indumentaria: {c.indumentaria_obligatoria}</p>}
                      {c.restricciones_medicas && <p className="text-sm text-slate-600">Restricciones: {c.restricciones_medicas}</p>}
                    </Tarjeta>
                  )}
                  {cc && (
                    <Tarjeta className="md:col-span-2">
                      <h3 className="mb-2 font-semibold text-slate-800">Condiciones de reserva</h3>
                      {cc.dias_anticipacion_reserva != null && <p className="text-sm text-slate-600">Reserve con {cc.dias_anticipacion_reserva} días de anticipación.</p>}
                      {cc.politica_reserva_cancelacion && <p className="text-sm text-slate-600">{cc.politica_reserva_cancelacion}</p>}
                      {cc.servicios_no_incluidos && <p className="text-sm text-slate-600">No incluye: {cc.servicios_no_incluidos}</p>}
                      {cc.recomendaciones_visitante && <p className="text-sm text-slate-600">Recomendaciones: {cc.recomendaciones_visitante}</p>}
                      {cc.permite_reprogramacion_clima && <p className="text-sm text-emerald-700">Se puede reprogramar por mal clima.</p>}
                    </Tarjeta>
                  )}
                </section>
              )}

              {datos.entidades_emergencia?.length > 0 && (
                <section>
                  <h2 className="mb-2 flex items-center gap-2 text-lg font-bold text-slate-800"><ShieldCheck className="size-5 text-teal-700" /> Atención de emergencias</h2>
                  <ul className="text-sm text-slate-600">
                    {datos.entidades_emergencia.map((e) => <li key={e.id}>{e.nombre}{e.tiempo_traslado_minutos != null ? ` · ${e.tiempo_traslado_minutos} min de traslado` : ""}</li>)}
                  </ul>
                </section>
              )}
            </article>

            <aside className="space-y-4">
              <Cotizador id={id} minimo={c?.cantidad_minima_visitantes} maximo={c?.cantidad_maxima_visitantes} />
              {canales.datos?.results?.length > 0 && (
                <Tarjeta>
                  <h2 className="mb-2 flex items-center gap-2 font-semibold text-slate-800"><Phone className="size-4 text-teal-700" /> Contacto del prestador</h2>
                  <ul className="space-y-1 text-sm text-slate-600">
                    {canales.datos.results.map((canal) => <li key={canal.id}>{canal.tipo_nombre}: <span className="font-medium text-slate-800">{canal.valor}</span></li>)}
                  </ul>
                </Tarjeta>
              )}
            </aside>
          </div>
        )}
      </EstadoCarga>
    </div>
  );
}
