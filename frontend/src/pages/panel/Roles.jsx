import { ShieldCheck } from "lucide-react";
import { useState } from "react";

import api, { mensajeError } from "../../api/cliente";
import { Alerta, Boton, Casilla, EstadoCarga, Tarjeta, Titulo } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";

/** Permisos de un rol: casillas por permiso y guardado con PATCH /roles/<id>/. */
function TarjetaRol({ rol, disponibles, onGuardado }) {
  const esAdmin = rol.codigo === "ADMIN";
  const [seleccion, setSeleccion] = useState(new Set(rol.permisos));
  const [estado, setEstado] = useState({ enviando: false, mensaje: null });
  const cambios = !esAdmin && (seleccion.size !== rol.permisos.length || rol.permisos.some((p) => !seleccion.has(p)));

  const alternar = (codigo) => {
    const nueva = new Set(seleccion);
    if (nueva.has(codigo)) nueva.delete(codigo);
    else nueva.add(codigo);
    setSeleccion(nueva);
    setEstado({ enviando: false, mensaje: null });
  };

  const guardar = async () => {
    setEstado({ enviando: true, mensaje: null });
    try {
      await api.patch(`/roles/${rol.id}/`, { permisos: disponibles.map((p) => p.codigo).filter((c) => seleccion.has(c)) });
      setEstado({ enviando: false, mensaje: { tipo: "exito", texto: "Permisos guardados. La API los aplica de inmediato; los usuarios ven su menú actualizado al recargar la página." } });
      onGuardado();
    } catch (e) {
      setEstado({ enviando: false, mensaje: { tipo: "error", texto: mensajeError(e) } });
    }
  };

  return (
    <Tarjeta>
      <div className="mb-1 flex items-center justify-between gap-2">
        <h2 className="font-semibold text-slate-800">{rol.nombre}</h2>
        <span className="text-xs text-slate-500">{rol.total_usuarios} usuario{rol.total_usuarios === 1 ? "" : "s"}</span>
      </div>
      <p className="mb-3 text-sm text-slate-500">{rol.descripcion}</p>
      {esAdmin && <Alerta className="mb-3">El Administrador siempre conserva todos los permisos.</Alerta>}
      <div className="space-y-1">
        {disponibles.map((p) => (
          <Casilla
            key={p.codigo}
            etiqueta={<span><span className="font-medium">{p.descripcion}</span> <code className="text-xs text-slate-400">{p.codigo}</code></span>}
            checked={esAdmin || seleccion.has(p.codigo)}
            disabled={esAdmin}
            onChange={() => alternar(p.codigo)}
          />
        ))}
      </div>
      {estado.mensaje && <Alerta tipo={estado.mensaje.tipo} className="mt-3">{estado.mensaje.texto}</Alerta>}
      {!esAdmin && (
        <div className="mt-4 flex justify-end gap-2 border-t border-slate-200 pt-3">
          <Boton variante="secundario" disabled={!cambios || estado.enviando} onClick={() => setSeleccion(new Set(rol.permisos))}>Deshacer</Boton>
          <Boton cargando={estado.enviando} disabled={!cambios} onClick={guardar}>Guardar permisos</Boton>
        </div>
      )}
    </Tarjeta>
  );
}

export default function Roles() {
  const { cargarPerfil } = useAuth();
  const roles = useApi("/roles/");
  const disponibles = useApi("/roles/permisos-disponibles/");
  return (
    <div>
      <Titulo titulo="Roles y permisos" subtitulo="Defina qué puede hacer cada rol sin tocar el código" />
      <p className="mb-6 flex items-center gap-2 text-sm text-slate-500"><ShieldCheck className="size-4 text-teal-700" /> Los permisos se guardan en la base de datos (tabla de roles) y los valida la API en cada petición.</p>
      <EstadoCarga cargando={(roles.cargando && !roles.datos) || (disponibles.cargando && !disponibles.datos)} error={roles.error || disponibles.error} recargar={() => { roles.recargar(); disponibles.recargar(); }}>
        <div className="grid gap-6 xl:grid-cols-3 lg:grid-cols-2">
          {(roles.datos || []).map((rol) => (
            <TarjetaRol key={rol.id} rol={rol} disponibles={disponibles.datos || []} onGuardado={() => { roles.recargar(); cargarPerfil(); }} />
          ))}
        </div>
      </EstadoCarga>
    </div>
  );
}
