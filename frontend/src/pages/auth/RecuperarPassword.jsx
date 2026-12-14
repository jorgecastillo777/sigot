import { MailCheck } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import api from "../../api/cliente";
import { Alerta, Boton, Campo } from "../../components/ui";
import { useFormulario } from "../../hooks/useFormulario";
import { correo, requerido } from "../../utils/validacion";
import ContenedorAuth from "./Contenedor";

export default function RecuperarPassword() {
  const [enviado, setEnviado] = useState(null);
  const f = useFormulario({ email: "" }, { email: [requerido("Ingrese su correo."), correo()] });

  return (
    <ContenedorAuth titulo="Recuperar contraseña" subtitulo="Te enviaremos un enlace para crear una nueva">
      {enviado ? (
        <div className="space-y-4 text-center">
          <MailCheck className="mx-auto size-12 text-emerald-600" />
          <p className="text-slate-600">{enviado}</p>
          <p className="text-sm text-slate-500">Revisa también la carpeta de spam. El enlace vence en 1 hora.</p>
          <Link to="/login" className="font-semibold text-teal-700 hover:underline">Volver a iniciar sesión</Link>
        </div>
      ) : (
        <form
          noValidate
          className="space-y-4"
          onSubmit={f.enviar(async ({ email }) => {
            const { data } = await api.post("/auth/recuperar-password/", { email: email.trim() });
            setEnviado(data.detail);
          })}
        >
          {f.mensaje && <Alerta tipo="error">{f.mensaje.texto}</Alerta>}
          <Campo {...f.campo("email")} type="email" etiqueta="Correo electrónico de tu cuenta" autoComplete="email" required />
          <Boton type="submit" tamano="lg" className="w-full" cargando={f.enviando}>Enviar enlace</Boton>
          <p className="text-center text-sm">
            <Link to="/login" className="font-semibold text-teal-700 hover:underline">Volver</Link>
          </p>
        </form>
      )}
    </ContenedorAuth>
  );
}
