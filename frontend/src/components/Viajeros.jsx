import { ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";

import api from "../api/cliente";
import { dinero } from "../utils/formato";
import { TIPOS_DOCUMENTO } from "../utils/validacion";
import { Campo, Casilla, Tarjeta } from "./ui";

/** Desde este número de personas la reserva es grupal (igual que en el backend). */
export const MIN_GRUPO = 6;

export const viajeroVacio = (titular = false, seguros = []) => ({
  nombres: "", apellidos: "", tipo_documento: "CC", numero_documento: "", telefono: "", email: "", es_titular: titular, seguros,
});

/** Viajero titular con los datos de un usuario (cliente que reserva o cliente seleccionado por el operador). */
export const viajeroDesdeUsuario = (usuario, seguros = []) => ({
  ...viajeroVacio(true, seguros),
  nombres: usuario.first_name || "",
  apellidos: usuario.last_name || "",
  tipo_documento: usuario.tipo_documento && usuario.tipo_documento !== "NIT" ? usuario.tipo_documento : "CC",
  numero_documento: usuario.numero_documento || "",
  telefono: usuario.telefono || "",
  email: usuario.email || "",
});

export function validarViajeros(viajeros, tipo, nombreGrupo) {
  const errores = {};
  const documentos = new Set();
  viajeros.forEach((v, i) => {
    if (!v.nombres.trim()) errores[`viajeros.${i}.nombres`] = "Obligatorio.";
    if (!v.apellidos.trim()) errores[`viajeros.${i}.apellidos`] = "Obligatorio.";
    if (!/^[A-Za-z0-9-]{4,20}$/.test(v.numero_documento)) errores[`viajeros.${i}.numero_documento`] = "Documento inválido (4 a 20 caracteres).";
    const clave = `${v.tipo_documento}-${v.numero_documento}`;
    if (v.numero_documento && documentos.has(clave)) errores[`viajeros.${i}.numero_documento`] = "Documento repetido.";
    documentos.add(clave);
    if (v.email && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email)) errores[`viajeros.${i}.email`] = "Correo inválido.";
    if (v.telefono && !/^\+?\d{7,15}$/.test(v.telefono)) errores[`viajeros.${i}.telefono`] = "Solo números (7 a 15).";
  });
  if (tipo === "GRUPAL" && !nombreGrupo.trim()) errores.nombre_grupo = "Indique el nombre del grupo.";
  return errores;
}

/** Lista de viajeros con sus errores; el error de un campo desaparece en cuanto se corrige. */
export function useViajeros(inicial) {
  const [viajeros, setViajeros] = useState(inicial);
  const [errores, setErrores] = useState({});

  const quitarErrores = (claves) =>
    setErrores((actuales) => (claves.some((c) => actuales[c]) ? Object.fromEntries(Object.entries(actuales).filter(([c]) => !claves.includes(c))) : actuales));

  const actualizar = (indice, cambios) => {
    setViajeros((actuales) => actuales.map((v, i) => (i === indice ? { ...v, ...cambios } : cambios.es_titular ? { ...v, es_titular: false } : v)));
    quitarErrores(Object.keys(cambios).map((campo) => `viajeros.${indice}.${campo}`));
  };

  const alternarSeguro = (indice, seguroId) =>
    setViajeros((actuales) =>
      actuales.map((v, i) => (i === indice ? { ...v, seguros: v.seguros.includes(seguroId) ? v.seguros.filter((s) => s !== seguroId) : [...v.seguros, seguroId] } : v)),
    );

  return { viajeros, setViajeros, errores, setErrores, actualizar, alternarSeguro, quitarErrores };
}

/** Calcula en el servidor subtotal, descuento, seguros y total cada vez que cambian las personas o los seguros. */
export function useCalculo(paqueteId, viajeros) {
  const [calculo, setCalculo] = useState(null);
  const personas = viajeros.length;
  const segurosClave = JSON.stringify(viajeros.map((v) => v.seguros));

  useEffect(() => {
    if (!paqueteId || !personas) return undefined;
    let vigente = true;
    const temporizador = setTimeout(() => {
      api
        .post("/reservas/calcular/", { paquete: paqueteId, num_personas: personas, seguros_por_viajero: JSON.parse(segurosClave) })
        .then(({ data }) => vigente && setCalculo(data))
        .catch(() => vigente && setCalculo(null));
    }, 300);
    return () => {
      vigente = false;
      clearTimeout(temporizador);
    };
  }, [paqueteId, personas, segurosClave]);

  return paqueteId ? calculo : null;
}

export function FichaViajero({ indice, viajero: v, errores, seguros = [], onCambiar, onSeguro }) {
  const error = (campo) => errores[`viajeros.${indice}.${campo}`];
  return (
    <Tarjeta>
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-semibold text-slate-800">Viajero {indice + 1}</h2>
        <label className="flex items-center gap-2 text-sm text-slate-600">
          <input type="radio" name="titular" checked={v.es_titular} onChange={() => onCambiar({ es_titular: true })} className="accent-teal-700" /> Titular de la reserva
        </label>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <Campo name={`nombres-${indice}`} etiqueta="Nombres" required value={v.nombres} onChange={(e) => onCambiar({ nombres: e.target.value })} error={error("nombres")} />
        <Campo name={`apellidos-${indice}`} etiqueta="Apellidos" required value={v.apellidos} onChange={(e) => onCambiar({ apellidos: e.target.value })} error={error("apellidos")} />
        <Campo como="select" name={`tipo-${indice}`} etiqueta="Tipo de documento" value={v.tipo_documento} onChange={(e) => onCambiar({ tipo_documento: e.target.value })}>
          {TIPOS_DOCUMENTO.filter(([c]) => c !== "NIT").map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
        </Campo>
        <Campo name={`documento-${indice}`} etiqueta="Número de documento" required value={v.numero_documento} onChange={(e) => onCambiar({ numero_documento: e.target.value })} error={error("numero_documento")} />
        <Campo name={`telefono-${indice}`} type="tel" etiqueta="Teléfono (opcional)" value={v.telefono} onChange={(e) => onCambiar({ telefono: e.target.value })} error={error("telefono")} />
        <Campo name={`email-${indice}`} type="email" etiqueta="Correo (opcional)" value={v.email} onChange={(e) => onCambiar({ email: e.target.value })} error={error("email")} />
      </div>
      {seguros.length > 0 && (
        <div className="mt-4 rounded-lg bg-slate-50 p-3">
          <p className="mb-2 flex items-center gap-1 text-sm font-semibold text-slate-700"><ShieldCheck className="size-4 text-teal-700" /> Seguro de viaje (opcional)</p>
          <div className="grid gap-1 sm:grid-cols-2">
            {seguros.map((s) => (
              <Casilla key={s.id} etiqueta={`${s.nombre}: ${dinero(s.costo)} ${s.tipo_cobro_display?.toLowerCase() || ""}`} checked={v.seguros.includes(s.id)} onChange={() => onSeguro(s.id)} />
            ))}
          </div>
        </div>
      )}
      {error("seguros") && <p className="mt-2 text-sm text-red-600">{error("seguros")}</p>}
    </Tarjeta>
  );
}

export function ResumenPrecio({ calculo, personas }) {
  if (!calculo) return <p className="text-sm text-slate-500">Calculando...</p>;
  return (
    <dl className="space-y-2 text-sm">
      <div className="flex justify-between"><dt className="text-slate-500">{dinero(calculo.precio_persona)} × {personas}</dt><dd>{dinero(calculo.subtotal)}</dd></div>
      {Number(calculo.descuento) > 0 && <div className="flex justify-between text-emerald-700"><dt>Descuento {calculo.oferta?.etiqueta}</dt><dd>-{dinero(calculo.descuento)}</dd></div>}
      {Number(calculo.total_seguros) > 0 && <div className="flex justify-between"><dt className="text-slate-500">Seguros</dt><dd>{dinero(calculo.total_seguros)}</dd></div>}
      <div className="flex justify-between border-t border-slate-200 pt-2 text-lg font-extrabold"><dt>Total</dt><dd>{dinero(calculo.total)}</dd></div>
    </dl>
  );
}
