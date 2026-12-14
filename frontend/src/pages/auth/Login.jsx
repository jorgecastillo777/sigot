import { Eye, EyeOff } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router";

import { Alerta, Boton, Campo } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useFormulario } from "../../hooks/useFormulario";
import { correo, requerido } from "../../utils/validacion";
import ContenedorAuth from "./Contenedor";

/** Solo se permite volver a rutas internas (evita redirecciones a sitios externos). */
export const rutaSegura = (ruta, porDefecto = "/panel") => (ruta && ruta.startsWith("/") && !ruta.startsWith("//") ? ruta : porDefecto);

export default function Login() {
  const { usuario, iniciarSesion } = useAuth();
  const [params] = useSearchParams();
  const navegar = useNavigate();
  const [ver, setVer] = useState(false);
  const siguiente = rutaSegura(params.get("siguiente"));
  const f = useFormulario({ email: "", password: "" }, { email: [requerido("Ingrese su correo."), correo()], password: [requerido("Ingrese su contraseña.")] });

  if (usuario) return <Navigate to={siguiente} replace />;

  return (
    <ContenedorAuth titulo="Bienvenido de nuevo" subtitulo="Inicia sesión para reservar y gestionar tus viajes">
      <form
        noValidate
        className="space-y-4"
        onSubmit={f.enviar(async ({ email, password }) => {
          await iniciarSesion(email.trim(), password);
          navegar(siguiente, { replace: true });
        })}
      >
        {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
        <Campo {...f.campo("email")} type="email" etiqueta="Correo electrónico" autoComplete="email" placeholder="tucorreo@ejemplo.com" required />
        <div className="relative">
          <Campo {...f.campo("password")} type={ver ? "text" : "password"} etiqueta="Contraseña" autoComplete="current-password" required />
          <button type="button" onClick={() => setVer(!ver)} className="absolute right-3 top-8 text-slate-400 hover:text-slate-600" aria-label={ver ? "Ocultar contraseña" : "Mostrar contraseña"}>
            {ver ? <EyeOff className="size-5" /> : <Eye className="size-5" />}
          </button>
        </div>
        <div className="text-right">
          <Link to="/recuperar-password" className="text-sm font-medium text-teal-700 hover:underline">¿Olvidaste tu contraseña?</Link>
        </div>
        <Boton type="submit" tamano="lg" className="w-full" cargando={f.enviando}>Iniciar sesión</Boton>
        <p className="text-center text-sm text-slate-500">
          ¿No tienes cuenta? <Link to="/registro" className="font-semibold text-teal-700 hover:underline">Regístrate</Link>
        </p>
      </form>
    </ContenedorAuth>
  );
}
