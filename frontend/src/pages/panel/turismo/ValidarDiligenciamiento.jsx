import { ArrowLeft } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import api from "../../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta } from "../../../components/ui";
import { useApi } from "../../../hooks/useApi";
import { useFormulario } from "../../../hooks/useFormulario";
import { fecha } from "../../../utils/formato";
import { requerido } from "../../../utils/validacion";

/** Validación de un diligenciamiento: la hace una persona distinta de quien lo elaboró. */
export default function ValidarDiligenciamiento() {
  const { id } = useParams();
  const navegar = useNavigate();
  const { datos: d, cargando, error, recargar } = useApi(`/turismo/diligenciamientos/${id}/`);
  const personas = useApi("/turismo/personas/", { page_size: 200 });
  const [listo, setListo] = useState(false);
  const f = useFormulario({ persona_valida: "" }, {
    persona_valida: [requerido("Seleccione quién valida."), (v) => (d && Number(v) === d.persona_elabora ? "Debe ser distinta de quien elaboró el instrumento." : null)],
  });

  const validar = f.enviar(async ({ persona_valida }) => {
    await api.post(`/turismo/diligenciamientos/${id}/validar/`, { persona_valida: Number(persona_valida) });
    setListo(true);
    setTimeout(() => navegar("/panel/gestion/turismo-diligenciamientos"), 1200);
  });

  return (
    <div className="max-w-2xl">
      <Link to="/panel/gestion/turismo-diligenciamientos" className="mb-4 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline">
        <ArrowLeft className="size-4" /> Volver a diligenciamientos
      </Link>
      <h1 className="mb-4 text-2xl font-bold text-slate-800">Validar diligenciamiento</h1>
      <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
        {d && (
          <Tarjeta>
            <dl className="mb-4 grid gap-2 text-sm sm:grid-cols-2">
              <div><dt className="text-slate-500">Instrumento</dt><dd className="font-medium">{d.instrumento_nombre}</dd></div>
              <div><dt className="text-slate-500">Prestador</dt><dd className="font-medium">{d.prestador_nombre}</dd></div>
              <div><dt className="text-slate-500">Recorrido</dt><dd className="font-medium">{d.recorrido_nombre || "-"}</dd></div>
              <div><dt className="text-slate-500">Fecha</dt><dd className="font-medium">{fecha(d.fecha_diligenciamiento)}</dd></div>
              <div><dt className="text-slate-500">Declaración de veracidad</dt><dd className="font-medium">{d.acepta_declaracion_veracidad ? "Aceptada" : "No aceptada"}</dd></div>
              <div><dt className="text-slate-500">Estado</dt><dd className="font-medium">{d.estado_nombre}</dd></div>
            </dl>
            {d.estado_codigo === "VALIDADO" ? (
              <Alerta tipo="exito">Este diligenciamiento ya fue validado el {fecha(d.fecha_validacion)}.</Alerta>
            ) : listo ? (
              <Alerta tipo="exito">Diligenciamiento validado. Volviendo a la lista...</Alerta>
            ) : (
              <form noValidate onSubmit={validar} className="space-y-4 border-t border-slate-200 pt-4">
                {!d.acepta_declaracion_veracidad && <Alerta tipo="error">No se puede validar: falta aceptar la declaración de veracidad (edítelo primero).</Alerta>}
                {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
                <Campo {...f.campo("persona_valida")} como="select" etiqueta="Persona que valida" required>
                  <option value="">{personas.cargando ? "Cargando..." : "Seleccione..."}</option>
                  {(personas.datos?.results || []).map((p) => <option key={p.id} value={p.id}>{p.nombre_completo}</option>)}
                </Campo>
                <div className="flex justify-end">
                  <Boton type="submit" cargando={f.enviando} disabled={!d.acepta_declaracion_veracidad}>Validar</Boton>
                </div>
              </form>
            )}
          </Tarjeta>
        )}
      </EstadoCarga>
    </div>
  );
}
