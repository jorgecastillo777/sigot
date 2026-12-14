// Pruebas del manejo de errores de la API (formato {"detail", "errores"} de SIGOT).
import { describe, expect, it } from "vitest";
import { erroresDeCampos, mensajeError } from "../api/cliente.js";

const respuesta = (data) => ({ response: { status: 400, data } });

describe("erroresDeCampos", () => {
  it("aplana errores anidados y listas", () => {
    const error = respuesta({
      detail: "Revise los datos.",
      errores: {
        email: ["Correo no válido."],
        empresa: { nit: ["NIT obligatorio."] },
        tarifas: [{ valor: ["Debe ser positivo."] }],
      },
    });
    expect(erroresDeCampos(error)).toEqual({
      email: "Correo no válido.",
      "empresa.nit": "NIT obligatorio.",
      "tarifas.0.valor": "Debe ser positivo.",
    });
  });

  it("devuelve un objeto vacío si no hay errores de campos", () => {
    expect(erroresDeCampos(new Error("x"))).toEqual({});
  });
});

describe("mensajeError", () => {
  it("usa el detail de la API", () => {
    expect(mensajeError(respuesta({ detail: "Sin cupos." }))).toBe("Sin cupos.");
  });

  it("informa la falta de conexión", () => {
    expect(mensajeError({})).toMatch(/No hay conexión/);
  });

  it("usa el mensaje por defecto", () => {
    expect(mensajeError(respuesta({}), "Falló")).toBe("Falló");
  });
});
