import { Briefcase, User } from "lucide-react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router";

import { Alerta, Boton, Campo, Casilla } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useFormulario } from "../../hooks/useFormulario";
import * as v from "../../utils/validacion";
import ContenedorAuth from "./Contenedor";

const REGLAS = {
  first_name: [v.requerido("Ingrese sus nombres."), v.maximo(150)],
  last_name: [v.requerido("Ingrese sus apellidos."), v.maximo(150)],
  email: [v.requerido("Ingrese su correo."), v.correo()],
  numero_documento: [v.requerido("Ingrese su número de documento."), v.documento()],
  telefono: [v.requerido("Ingrese un teléfono de contacto."), v.telefono()],
  password: [v.requerido("Cree una contraseña."), v.contrasena()],
  password_confirmacion: [v.requerido("Confirme su contraseña."), v.igualA("password", "Las contraseñas no coinciden.")],
  acepta_tratamiento_datos: [v.aceptado("Debe aceptar la política de tratamiento de datos.")],
};
const REGLAS_EMPRESA = {
  razon_social: [v.requerido("Ingrese la razón social.")],
  nit: [v.requerido("Ingrese el NIT."), v.patron(/^\d{6,12}(-\d)?$/, "Formato: 900123456-1")],
  whatsapp: [v.patron(/^\d{10,15}$/, "Con indicativo y sin espacios. Ej: 573001234567")],
};

export default function Registro() {
  const { usuario, registrarse } = useAuth();
  const [params] = useSearchParams();
  const navegar = useNavigate();
  const f = useFormulario(
    {
      tipo_cuenta: params.get("tipo") === "OPERADOR" ? "OPERADOR" : "CLIENTE",
      first_name: "", last_name: "", email: "", tipo_documento: "CC", numero_documento: "", telefono: "",
      password: "", password_confirmacion: "", acepta_tratamiento_datos: false,
      razon_social: "", nit: "", rnt: "", ciudad: "", whatsapp: "",
    },
    REGLAS,
  );
  const esOperador = f.valores.tipo_cuenta === "OPERADOR";

  if (usuario) return <Navigate to="/panel" replace />;

  const registrar = async (valores) => {
    const { razon_social, nit, rnt, ciudad, whatsapp, ...datos } = valores;
    if (esOperador) datos.empresa = { razon_social, nit, rnt, ciudad, whatsapp, telefono: valores.telefono, email_contacto: valores.email };
    await registrarse(datos);
    navegar("/panel", { replace: true, state: { bienvenida: true } });
  };
  // los errores del servidor para la empresa llegan como "empresa.nit"
  const errorEmpresa = (campo) => f.errores[campo] || f.errores[`empresa.${campo}`];

  return (
    <ContenedorAuth titulo="Crea tu cuenta" subtitulo="Reserva viajes o publica los paquetes de tu empresa" ancho="max-w-2xl">
      <form noValidate className="space-y-5" onSubmit={f.enviar(registrar, esOperador ? REGLAS_EMPRESA : {})}>
        <div className="grid grid-cols-2 gap-3" role="radiogroup" aria-label="Tipo de cuenta">
          {[
            ["CLIENTE", "Soy viajero", "Reservo paquetes", User],
            ["OPERADOR", "Soy operador", "Publico paquetes", Briefcase],
          ].map(([valor, titulo, texto, Icono]) => (
            <button
              type="button"
              key={valor}
              role="radio"
              aria-checked={f.valores.tipo_cuenta === valor}
              onClick={() => f.asignar("tipo_cuenta", valor)}
              className={`flex items-center gap-3 rounded-xl p-4 text-left ring-2 transition ${f.valores.tipo_cuenta === valor ? "bg-teal-50 ring-teal-600" : "ring-slate-200 hover:ring-slate-300"}`}
            >
              <Icono className="size-6 text-teal-700" />
              <span>
                <span className="block font-semibold text-slate-800">{titulo}</span>
                <span className="text-xs text-slate-500">{texto}</span>
              </span>
            </button>
          ))}
        </div>
        {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
        <div className="grid gap-4 sm:grid-cols-2">
          <Campo {...f.campo("first_name")} etiqueta="Nombres" autoComplete="given-name" required />
          <Campo {...f.campo("last_name")} etiqueta="Apellidos" autoComplete="family-name" required />
          <Campo {...f.campo("email")} type="email" etiqueta="Correo electrónico" autoComplete="email" required className="sm:col-span-2" ayuda="Aquí recibirás la confirmación de tus reservas." />
          <Campo {...f.campo("tipo_documento")} como="select" etiqueta="Tipo de documento" required>
            {v.TIPOS_DOCUMENTO.filter(([c]) => c !== "NIT").map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
          </Campo>
          <Campo {...f.campo("numero_documento")} etiqueta="Número de documento" required />
          <Campo {...f.campo("telefono")} type="tel" etiqueta="Teléfono celular" autoComplete="tel" placeholder="3001234567" required />
          <div className="hidden sm:block" />
          <Campo {...f.campo("password")} type="password" etiqueta="Contraseña" autoComplete="new-password" required ayuda="Mínimo 8 caracteres; no solo números." />
          <Campo {...f.campo("password_confirmacion")} type="password" etiqueta="Confirmar contraseña" autoComplete="new-password" required />
        </div>
        {esOperador && (
          <fieldset className="space-y-4 rounded-xl bg-slate-50 p-4">
            <legend className="px-1 font-semibold text-slate-800">Datos de la empresa</legend>
            <div className="grid gap-4 sm:grid-cols-2">
              <Campo {...f.campo("razon_social")} error={errorEmpresa("razon_social")} etiqueta="Razón social" required />
              <Campo {...f.campo("nit")} error={errorEmpresa("nit")} etiqueta="NIT" placeholder="900123456-1" required />
              <Campo {...f.campo("rnt")} error={errorEmpresa("rnt")} etiqueta="Registro Nacional de Turismo (RNT)" />
              <Campo {...f.campo("ciudad")} error={errorEmpresa("ciudad")} etiqueta="Ciudad" />
              <Campo {...f.campo("whatsapp")} error={errorEmpresa("whatsapp")} etiqueta="WhatsApp de atención" placeholder="573001234567" className="sm:col-span-2" ayuda="Los clientes te escribirán a este número desde tus paquetes." />
            </div>
            <Alerta tipo="info">Un administrador revisará tus datos antes de que puedas publicar paquetes.</Alerta>
          </fieldset>
        )}
        <Casilla
          name="acepta_tratamiento_datos"
          checked={f.valores.acepta_tratamiento_datos}
          onChange={f.cambiar}
          error={f.errores.acepta_tratamiento_datos}
          etiqueta="Autorizo el tratamiento de mis datos personales conforme a la Ley 1581 de 2012 para gestionar mis reservas y comunicaciones."
        />
        <Boton type="submit" tamano="lg" className="w-full" cargando={f.enviando}>Crear cuenta</Boton>
        <p className="text-center text-sm text-slate-500">
          ¿Ya tienes cuenta? <Link to="/login" className="font-semibold text-teal-700 hover:underline">Inicia sesión</Link>
        </p>
      </form>
    </ContenedorAuth>
  );
}
