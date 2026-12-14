import { Plus, Trash2 } from "lucide-react";

import { Boton, Campo, Casilla } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { useFormulario } from "../../hooks/useFormulario";
import * as v from "../../utils/validacion";
import { OPCIONES } from "./recursos";

/** Reglas de validación a partir de la configuración de cada campo. */
export function reglasDe(campos) {
  const reglas = {};
  for (const c of campos) {
    const lista = [];
    if (c.requerido) lista.push(v.requerido());
    if (c.tipo === "email") lista.push(v.correo());
    if (c.max && c.tipo !== "number") lista.push(v.maximo(c.max));
    if (c.min && ["text", "password", undefined].includes(c.tipo)) lista.push(v.minimo(c.min));
    if (c.tipo === "number") lista.push(v.numeroEntre(c.min ?? -Infinity, c.max));
    if (c.patron) lista.push(v.patron(...c.patron));
    if (c.futura) lista.push(v.fechaFutura());
    if (c.validar) lista.push(c.validar);
    reglas[c.nombre] = lista;
  }
  return reglas;
}

function useOpciones(campo, usuario) {
  const params = typeof campo.opciones.params === "function" ? campo.opciones.params(usuario) : campo.opciones.params;
  const { datos, cargando } = useApi(campo.opciones.endpoint, params);
  const lista = (Array.isArray(datos) ? datos : datos?.results || []).filter((o) => !campo.opciones.filtrar || campo.opciones.filtrar(o, usuario));
  const texto = (o) => (typeof campo.opciones.texto === "function" ? campo.opciones.texto(o) : o[campo.opciones.texto || "nombre"]);
  return [lista.map((o) => [o.id, texto(o)]), cargando];
}

function Opciones({ campo, usuario, children }) {
  const [opciones, cargando] = useOpciones(campo, usuario);
  return children(opciones, cargando);
}

/** Select con opciones de la API: se vuelve a renderizar completo al llegar los datos para mostrar el valor guardado. */
function SelectRemoto({ campo, usuario, ...props }) {
  const [opciones, cargando] = useOpciones(campo, usuario);
  return (
    <Campo {...props} como="select">
      <option value="">{cargando ? "Cargando..." : campo.opcional ? "Ninguno" : "Seleccione..."}</option>
      {opciones.map(([id, texto]) => (
        <option key={id} value={id}>{texto}</option>
      ))}
    </Campo>
  );
}

function SelectorMultiple({ campo, valor = [], onChange, error, usuario }) {
  const seleccion = new Set(valor);
  const alternar = (id) => onChange(seleccion.has(id) ? valor.filter((x) => x !== id) : [...valor, id]);
  return (
    <fieldset className="col-span-full">
      <legend className="mb-1 text-sm font-medium text-slate-700">
        {campo.etiqueta}
        {campo.requerido && <span className="text-red-500"> *</span>}
      </legend>
      <Opciones campo={campo} usuario={usuario}>
        {(opciones, cargando) => (
          <div className={`grid max-h-44 gap-1 overflow-y-auto rounded-lg border p-2 sm:grid-cols-2 ${error ? "border-red-400" : "border-slate-300"}`}>
            {cargando && <p className="text-sm text-slate-500">Cargando opciones...</p>}
            {!cargando && opciones.length === 0 && <p className="text-sm text-slate-500">No hay opciones disponibles.</p>}
            {opciones.map(([id, texto]) => (
              <Casilla key={id} etiqueta={texto} checked={seleccion.has(id)} onChange={() => alternar(id)} />
            ))}
          </div>
        )}
      </Opciones>
      {error && <p className="mt-1 text-sm text-red-600">{error}</p>}
    </fieldset>
  );
}

function EditorHoteles({ campo, valor = [], onChange, error, errores, usuario }) {
  const actualizar = (indice, cambios) => onChange(valor.map((h, i) => (i === indice ? { ...h, ...cambios } : h)));
  return (
    <fieldset className="col-span-full">
      <legend className="mb-1 text-sm font-medium text-slate-700">{campo.etiqueta}</legend>
      <Opciones campo={campo} usuario={usuario}>
        {(opciones) => (
          <div className="space-y-2">
            {valor.map((h, i) => (
              <div key={i} className="grid grid-cols-[1fr_6rem_9rem_auto] items-start gap-2">
                <Campo como="select" aria-label="Hotel" value={h.hotel ?? ""} onChange={(e) => actualizar(i, { hotel: Number(e.target.value) || "" })} error={errores[`hoteles.${i}.hotel`]}>
                  <option value="">Seleccione un hotel</option>
                  {opciones.map(([id, texto]) => (
                    <option key={id} value={id}>{texto}</option>
                  ))}
                </Campo>
                <Campo type="number" min={1} aria-label="Noches" value={h.noches ?? ""} onChange={(e) => actualizar(i, { noches: Number(e.target.value) })} error={errores[`hoteles.${i}.noches`]} />
                <Campo como="select" aria-label="Habitación" value={h.tipo_habitacion} onChange={(e) => actualizar(i, { tipo_habitacion: e.target.value })}>
                  {OPCIONES.tiposHabitacion.map(([valorOpcion, texto]) => (
                    <option key={valorOpcion} value={valorOpcion}>{texto}</option>
                  ))}
                </Campo>
                <Boton variante="fantasma" onClick={() => onChange(valor.filter((_, j) => j !== i))} aria-label="Quitar hotel">
                  <Trash2 className="size-4 text-red-600" />
                </Boton>
              </div>
            ))}
            <Boton variante="secundario" tamano="sm" onClick={() => onChange([...valor, { hotel: "", noches: 1, tipo_habitacion: "DOBLE" }])}>
              <Plus className="size-4" /> Agregar hotel
            </Boton>
          </div>
        )}
      </Opciones>
      {error && <p className="mt-1 text-sm text-red-600">{error}</p>}
    </fieldset>
  );
}

/** Convierte los valores del formulario al formato que espera la API. */
function aPayload(campos, valores) {
  const datos = {};
  for (const c of campos) {
    let valor = valores[c.nombre];
    if (c.tipo === "number") valor = valor === "" || valor === null || valor === undefined ? null : Number(valor);
    else if (c.tipo === "select" && c.opciones) valor = valor === "" || valor == null ? null : Number(valor);
    else if (c.tipo === "hoteles") valor = (valor || []).filter((h) => h.hotel);
    else if (["date", "time"].includes(c.tipo) && !valor) valor = null;
    if (c.tipo === "password" && !valor) continue;
    datos[c.nombre] = valor;
  }
  return datos;
}

export default function FormularioRecurso({ recurso, inicial, onGuardar, onCancelar }) {
  const { usuario, esAdmin } = useAuth();
  const editando = Boolean(inicial?.id);
  const campos = recurso.campos.filter((c) => (!c.soloAdmin || esAdmin) && (!c.soloCrear || !editando));
  const valoresIniciales = Object.fromEntries(
    campos.map((c) => [c.nombre, inicial?.[c.nombre] ?? c.inicial ?? (c.tipo === "checkbox" ? false : ["multiselect", "hoteles"].includes(c.tipo) ? [] : "")]),
  );
  const f = useFormulario(valoresIniciales, reglasDe(campos));

  return (
    <form noValidate onSubmit={f.enviar((valores) => onGuardar(aPayload(campos, valores)))} className="space-y-4">
      {f.mensaje && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700 ring-1 ring-red-200">{f.mensaje.texto}</p>}
      <div className="grid gap-4 sm:grid-cols-2">
        {campos.map((c) => {
          const comun = { ...f.campo(c.nombre), etiqueta: c.etiqueta, ayuda: c.ayuda, required: c.requerido, className: c.ancho === "completo" ? "sm:col-span-2" : "" };
          if (c.tipo === "checkbox")
            return <Casilla key={c.nombre} name={c.nombre} etiqueta={c.etiqueta} checked={Boolean(f.valores[c.nombre])} onChange={f.cambiar} error={f.errores[c.nombre]} className="sm:col-span-2" />;
          if (c.tipo === "multiselect")
            return <SelectorMultiple key={c.nombre} campo={c} valor={f.valores[c.nombre]} onChange={(x) => f.asignar(c.nombre, x)} error={f.errores[c.nombre]} usuario={usuario} />;
          if (c.tipo === "hoteles")
            return <EditorHoteles key={c.nombre} campo={c} valor={f.valores[c.nombre]} onChange={(x) => f.asignar(c.nombre, x)} error={f.errores[c.nombre]} errores={f.errores} usuario={usuario} />;
          if (c.tipo === "textarea") return <Campo key={c.nombre} {...comun} como="textarea" />;
          if (c.tipo === "select" && c.opciones) return <SelectRemoto key={c.nombre} {...comun} campo={c} usuario={usuario} />;
          if (c.tipo === "select")
            return (
              <Campo key={c.nombre} {...comun} como="select">
                <option value="">Seleccione...</option>
                {c.valores.map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
              </Campo>
            );
          return <Campo key={c.nombre} {...comun} type={c.tipo || "text"} step={c.paso} min={c.tipo === "number" ? c.min : undefined} max={c.tipo === "number" ? c.max : undefined} />;
        })}
      </div>
      <div className="flex justify-end gap-2 border-t border-slate-200 pt-4">
        <Boton variante="secundario" onClick={onCancelar}>Cancelar</Boton>
        <Boton type="submit" cargando={f.enviando}>{editando ? "Guardar cambios" : `Crear ${recurso.singular}`}</Boton>
      </div>
    </form>
  );
}
