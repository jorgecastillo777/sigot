import { useState } from "react";

import { erroresDeCampos, mensajeError } from "../api/cliente";
import { validar } from "../utils/validacion";

/** Estado, validación y envío de formularios con errores por campo (del cliente y del servidor). */
export function useFormulario(inicial, reglas = {}) {
  const [valores, setValores] = useState(inicial);
  const [errores, setErrores] = useState({});
  const [enviando, setEnviando] = useState(false);
  const [mensaje, setMensaje] = useState(null);

  const asignar = (nombre, valor) => {
    setValores((actuales) => ({ ...actuales, [nombre]: valor }));
    setErrores((actuales) => ({ ...actuales, [nombre]: undefined }));
  };

  const cambiar = (evento) => {
    const { name, value, type, checked } = evento.target;
    asignar(name, type === "checkbox" ? checked : value);
  };

  const enviar = (accion, reglasExtra) => async (evento) => {
    evento?.preventDefault();
    setMensaje(null);
    const encontrados = validar(valores, { ...reglas, ...(reglasExtra || {}) });
    setErrores(encontrados);
    if (Object.keys(encontrados).length) {
      setMensaje({ tipo: "error", texto: "Revise los campos marcados en rojo." });
      return;
    }
    setEnviando(true);
    try {
      await accion(valores);
    } catch (error) {
      setErrores(erroresDeCampos(error));
      setMensaje({ tipo: "error", texto: mensajeError(error) });
    } finally {
      setEnviando(false);
    }
  };

  const campo = (nombre) => ({ name: nombre, value: valores[nombre] ?? "", onChange: cambiar, error: errores[nombre] });

  return { valores, setValores, asignar, errores, setErrores, enviando, mensaje, setMensaje, cambiar, enviar, campo };
}
