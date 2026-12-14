import { CheckCircle2 } from "lucide-react";
import { useState } from "react";
import { Link, useSearchParams } from "react-router";

import api from "../../api/cliente";
import { Alerta, Boton, Campo } from "../../components/ui";
import { useFormulario } from "../../hooks/useFormulario";
import { contrasena, igualA, requerido } from "../../utils/validacion";
import ContenedorAuth from "./Contenedor";

export default function RestablecerPassword() {
  const [params] = useSearchParams();
  const [listo, setListo] = useState(false);
  const uid = params.get("uid");
  const token = params.get("token");
  const f = useFormulario(
    { password: "", password_confirmacion: "" },
    { password: [requerido("Cree una contraseña."), contrasena()], password_confirmacion: [requerido("Confirme la contraseña."), igualA("password", "Las contraseñas no coinciden.")] },
  );

  if (!uid || !token)
    return (
      <ContenedorAuth titulo="Enlace inválido">
        <Alerta tipo="error">El enlace de recuperación está incompleto. Solicita uno nuevo.</Alerta>
        <Link to="/recuperar-password" className="mt-4 block text-center font-semibold text-teal-700 hover:underline">Solicitar nuevo enlace</Link>
      </ContenedorAuth>
    );

  return (
    <ContenedorAuth titulo="Nueva contraseña" subtitulo="Elige una contraseña segura que no uses en otros sitios">
      {listo ? (
        <div className="space-y-4 text-center">
          <CheckCircle2 className="mx-auto size-12 text-emerald-600" />
          <p className="text-slate-600">Tu contraseña fue actualizada.</p>
          <Link to="/login" className="inline-block rounded-lg bg-teal-700 px-5 py-2.5 font-medium text-white hover:bg-teal-800">Iniciar sesión</Link>
        </div>
      ) : (
        <form
          noValidate
          className="space-y-4"
          onSubmit={f.enviar(async (valores) => {
            await api.post("/auth/restablecer-password/", { uid, token, ...valores });
            setListo(true);
          })}
        >
          {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
          <Campo {...f.campo("password")} type="password" etiqueta="Nueva contraseña" autoComplete="new-password" required ayuda="Mínimo 8 caracteres; no solo números." />
          <Campo {...f.campo("password_confirmacion")} type="password" etiqueta="Confirmar contraseña" autoComplete="new-password" required />
          <Boton type="submit" tamano="lg" className="w-full" cargando={f.enviando}>Guardar contraseña</Boton>
        </form>
      )}
    </ContenedorAuth>
  );
}
