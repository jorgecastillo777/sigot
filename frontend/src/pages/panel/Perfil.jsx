import { Camera, UserCircle } from "lucide-react";
import { useState } from "react";

import api, { erroresDeCampos, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta, Titulo } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { useFormulario } from "../../hooks/useFormulario";
import * as v from "../../utils/validacion";

function DatosPersonales() {
  const { usuario, setUsuario } = useAuth();
  const [ok, setOk] = useState(false);
  const f = useFormulario(
    { first_name: usuario.first_name, last_name: usuario.last_name, tipo_documento: usuario.tipo_documento || "CC", numero_documento: usuario.numero_documento || "", telefono: usuario.telefono || "" },
    { first_name: [v.requerido()], last_name: [v.requerido()], numero_documento: [v.documento()], telefono: [v.telefono()] },
  );
  return (
    <Tarjeta>
      <h2 className="mb-4 font-semibold text-slate-800">Datos personales</h2>
      <form
        noValidate
        className="grid gap-4 sm:grid-cols-2"
        onSubmit={f.enviar(async (valores) => {
          setOk(false);
          const { data } = await api.patch("/auth/perfil/", valores);
          setUsuario(data);
          setOk(true);
        })}
      >
        {f.mensaje && <Alerta tipo="error" className="sm:col-span-2">{f.mensaje.texto}</Alerta>}
        {ok && <Alerta tipo="exito" className="sm:col-span-2">Datos actualizados.</Alerta>}
        <Campo {...f.campo("first_name")} etiqueta="Nombres" required />
        <Campo {...f.campo("last_name")} etiqueta="Apellidos" required />
        <Campo {...f.campo("tipo_documento")} como="select" etiqueta="Tipo de documento">
          {v.TIPOS_DOCUMENTO.map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
        </Campo>
        <Campo {...f.campo("numero_documento")} etiqueta="Número de documento" />
        <Campo {...f.campo("telefono")} type="tel" etiqueta="Teléfono" />
        <Campo name="email" etiqueta="Correo (no editable)" value={usuario.email} disabled />
        <div className="sm:col-span-2"><Boton type="submit" cargando={f.enviando}>Guardar</Boton></div>
      </form>
    </Tarjeta>
  );
}

const TIPOS_IMAGEN = ["image/jpeg", "image/png", "image/webp"];

/** Foto de perfil: valida tipo y tamaño antes de enviarla (la API vuelve a validar). */
function FotoPerfil() {
  const { usuario, setUsuario } = useAuth();
  const [estado, setEstado] = useState({ enviando: false, mensaje: null });

  const enviar = async (foto) => {
    const formulario = new FormData();
    formulario.append("foto", foto ?? "");
    setEstado({ enviando: true, mensaje: null });
    try {
      const { data } = await api.patch("/auth/perfil/", formulario);
      setUsuario(data);
      setEstado({ enviando: false, mensaje: { tipo: "exito", texto: foto ? "Foto actualizada." : "Foto eliminada." } });
    } catch (e) {
      setEstado({ enviando: false, mensaje: { tipo: "error", texto: erroresDeCampos(e).foto || mensajeError(e) } });
    }
  };

  const elegir = (e) => {
    const archivo = e.target.files?.[0];
    e.target.value = "";
    if (!archivo) return;
    if (!TIPOS_IMAGEN.includes(archivo.type)) return setEstado({ mensaje: { tipo: "error", texto: "Solo se permiten imágenes JPG, PNG o WEBP." } });
    if (archivo.size > 5 * 1024 * 1024) return setEstado({ mensaje: { tipo: "error", texto: "La imagen no puede superar 5 MB." } });
    enviar(archivo);
  };

  return (
    <Tarjeta className="flex flex-col items-center gap-3 text-center lg:col-span-2 sm:flex-row sm:text-left">
      {usuario.foto_url ? (
        <img src={usuario.foto_url} alt="Foto de perfil" className="size-20 rounded-full object-cover ring-2 ring-teal-100" />
      ) : (
        <UserCircle className="size-20 text-slate-300" />
      )}
      <div className="flex-1">
        <p className="font-semibold text-slate-800">{usuario.first_name} {usuario.last_name}</p>
        <p className="text-sm text-slate-500">{usuario.rol_nombre} · {usuario.email}</p>
        {estado.mensaje && <Alerta tipo={estado.mensaje.tipo} className="mt-2">{estado.mensaje.texto}</Alerta>}
      </div>
      <div className="flex gap-2">
        <label className={`inline-flex cursor-pointer items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 font-medium text-white shadow-sm hover:bg-teal-800 ${estado.enviando ? "pointer-events-none opacity-60" : ""}`}>
          <Camera className="size-4" /> {estado.enviando ? "Subiendo..." : "Cambiar foto"}
          <input type="file" accept="image/jpeg,image/png,image/webp" onChange={elegir} className="sr-only" />
        </label>
        {usuario.foto_url && (
          <Boton variante="secundario" disabled={estado.enviando} onClick={() => window.confirm("¿Quitar la foto de perfil?") && enviar(null)}>Quitar</Boton>
        )}
      </div>
    </Tarjeta>
  );
}

function CambiarContrasena() {
  const [ok, setOk] = useState(false);
  const inicial = { password_actual: "", password_nueva: "", password_confirmacion: "" };
  const f = useFormulario(inicial, {
    password_actual: [v.requerido()],
    password_nueva: [v.requerido(), v.contrasena(), (valor, todos) => (valor && valor === todos.password_actual ? "Debe ser diferente a la actual." : null)],
    password_confirmacion: [v.requerido(), v.igualA("password_nueva", "Las contraseñas no coinciden.")],
  });
  return (
    <Tarjeta>
      <h2 className="mb-4 font-semibold text-slate-800">Cambiar contraseña</h2>
      <form
        noValidate
        className="space-y-4"
        onSubmit={f.enviar(async (valores) => {
          setOk(false);
          await api.post("/auth/cambiar-password/", valores);
          f.setValores(inicial);
          setOk(true);
        })}
      >
        {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
        {ok && <Alerta tipo="exito">Contraseña actualizada.</Alerta>}
        <Campo {...f.campo("password_actual")} type="password" etiqueta="Contraseña actual" autoComplete="current-password" required />
        <Campo {...f.campo("password_nueva")} type="password" etiqueta="Nueva contraseña" autoComplete="new-password" required />
        <Campo {...f.campo("password_confirmacion")} type="password" etiqueta="Confirmar nueva contraseña" autoComplete="new-password" required />
        <Boton type="submit" cargando={f.enviando}>Actualizar contraseña</Boton>
      </form>
    </Tarjeta>
  );
}

function FormularioEmpresa({ empresa, onGuardado }) {
  const [ok, setOk] = useState(false);
  const f = useFormulario(
    { razon_social: empresa.razon_social || "", nit: empresa.nit || "", rnt: empresa.rnt || "", ciudad: empresa.ciudad || "", direccion: empresa.direccion || "", telefono: empresa.telefono || "", whatsapp: empresa.whatsapp || "", email_contacto: empresa.email_contacto || "", sitio_web: empresa.sitio_web || "", descripcion: empresa.descripcion || "" },
    { razon_social: [v.requerido()], nit: [v.requerido(), v.patron(/^\d{6,12}(-\d)?$/, "Formato: 900123456-1")], whatsapp: [v.patron(/^\d{10,15}$/, "Con indicativo, sin espacios. Ej: 573001234567")], telefono: [v.telefono()], email_contacto: [v.correo()] },
  );
  return (
    <Tarjeta className="lg:col-span-2">
      <h2 className="mb-1 font-semibold text-slate-800">Mi empresa</h2>
      <p className="mb-4 text-sm text-slate-500">{empresa.aprobado ? "Empresa aprobada: tus paquetes publicados son visibles." : "Pendiente de aprobación por un administrador."}</p>
      <form
        noValidate
        className="grid gap-4 sm:grid-cols-2"
        onSubmit={f.enviar(async (valores) => {
          setOk(false);
          await api.patch("/operadores/mi-empresa/", valores);
          setOk(true);
          onGuardado();
        })}
      >
        {f.mensaje && <Alerta tipo="error" className="sm:col-span-2">{f.mensaje.texto}</Alerta>}
        {ok && <Alerta tipo="exito" className="sm:col-span-2">Datos de la empresa actualizados.</Alerta>}
        <Campo {...f.campo("razon_social")} etiqueta="Razón social" required />
        <Campo {...f.campo("nit")} etiqueta="NIT" required />
        <Campo {...f.campo("rnt")} etiqueta="RNT" />
        <Campo {...f.campo("ciudad")} etiqueta="Ciudad" />
        <Campo {...f.campo("direccion")} etiqueta="Dirección" />
        <Campo {...f.campo("telefono")} type="tel" etiqueta="Teléfono" />
        <Campo {...f.campo("whatsapp")} etiqueta="WhatsApp de atención" ayuda="Los clientes te escriben a este número desde tus paquetes." />
        <Campo {...f.campo("email_contacto")} type="email" etiqueta="Correo de contacto" />
        <Campo {...f.campo("sitio_web")} type="url" etiqueta="Sitio web" className="sm:col-span-2" />
        <Campo {...f.campo("descripcion")} como="textarea" etiqueta="Descripción" className="sm:col-span-2" />
        <div className="sm:col-span-2"><Boton type="submit" cargando={f.enviando}>Guardar empresa</Boton></div>
      </form>
    </Tarjeta>
  );
}

function MiEmpresa() {
  const { cargarPerfil } = useAuth();
  const { datos, cargando, error, recargar } = useApi("/operadores/mi-empresa/");
  return (
    <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
      {datos && <FormularioEmpresa empresa={datos} onGuardado={cargarPerfil} />}
    </EstadoCarga>
  );
}

export default function Perfil() {
  const { esOperador } = useAuth();
  return (
    <div>
      <Titulo titulo="Mi perfil" subtitulo="Actualiza tus datos y tu contraseña" />
      <div className="grid gap-6 lg:grid-cols-2">
        <FotoPerfil />
        <DatosPersonales />
        <CambiarContrasena />
        {esOperador && <MiEmpresa />}
      </div>
    </div>
  );
}
