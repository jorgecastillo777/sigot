/** Reglas de validación reutilizables: cada regla devuelve un mensaje de error o null. */
const vacio = (v) => v === undefined || v === null || (typeof v === "string" && v.trim() === "") || (Array.isArray(v) && v.length === 0);

export const requerido = (mensaje = "Este campo es obligatorio.") => (v) => (vacio(v) ? mensaje : null);
export const correo = () => (v) => (!vacio(v) && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? "Ingrese un correo electrónico válido." : null);
export const minimo = (n) => (v) => (!vacio(v) && String(v).trim().length < n ? `Debe tener al menos ${n} caracteres.` : null);
export const maximo = (n) => (v) => (!vacio(v) && String(v).length > n ? `Máximo ${n} caracteres.` : null);
export const patron = (expresion, mensaje) => (v) => (!vacio(v) && !expresion.test(String(v)) ? mensaje : null);
export const numeroEntre = (min, max, mensaje) => (v) =>
  !vacio(v) && (Number.isNaN(Number(v)) || Number(v) < min || (max !== undefined && Number(v) > max))
    ? mensaje || `Ingrese un valor entre ${min} y ${max ?? "∞"}.`
    : null;
export const igualA = (campo, mensaje) => (v, todos) => (v !== todos[campo] ? mensaje : null);
export const aceptado = (mensaje) => (v) => (!v ? mensaje : null);
export const fechaFutura = (mensaje = "La fecha debe ser posterior a hoy.") => (v) =>
  !vacio(v) && v <= new Date().toLocaleDateString("en-CA") ? mensaje : null;

export const telefono = () => patron(/^\+?\d{7,15}$/, "Ingrese solo números (7 a 15 dígitos).");
export const documento = () => patron(/^[A-Za-z0-9-]{4,20}$/, "Documento inválido (4 a 20 letras, números o guiones).");
export const contrasena = () => (v) =>
  !vacio(v) && (v.length < 8 || /^\d+$/.test(v)) ? "Mínimo 8 caracteres y no puede ser solo números." : null;

export function validar(valores, reglas) {
  const errores = {};
  for (const [campo, lista] of Object.entries(reglas)) {
    for (const regla of lista) {
      const mensaje = regla(valores[campo], valores);
      if (mensaje) {
        errores[campo] = mensaje;
        break;
      }
    }
  }
  return errores;
}

export const TIPOS_DOCUMENTO = [
  ["CC", "Cédula de ciudadanía"],
  ["CE", "Cédula de extranjería"],
  ["TI", "Tarjeta de identidad"],
  ["PA", "Pasaporte"],
  ["NIT", "NIT"],
];
