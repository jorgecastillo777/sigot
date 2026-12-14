// Pruebas de las reglas de los formularios oficiales (FRM-POR-MV-02 y FT-TN-MV-01) en el navegador.
import { describe, expect, it } from "vitest";
import { aNumero, errorTarifas, horaCorta, TARIFAS_FORMATO } from "../pages/panel/turismo/formularios/Documento.jsx";
import { nombreCorto, num, vacio } from "../pages/panel/turismo/formularios/comun.jsx";

describe("errorTarifas", () => {
  it("acepta los rangos del formato (1-3, 4-8, 9+) con valores", () => {
    const filas = TARIFAS_FORMATO.map((f, i) => ({ ...f, valor: 90000 - i * 10000 }));
    expect(errorTarifas(filas)).toBeNull();
  });

  it("exige al menos una tarifa", () => {
    expect(errorTarifas(TARIFAS_FORMATO)).toMatch(/al menos una tarifa/);
  });

  it("exige completar el valor de cada rango", () => {
    expect(errorTarifas([{ desde: 1, hasta: 3, valor: 50000 }, { desde: 4, hasta: 8, valor: null }])).toMatch(/Complete el valor/);
  });

  it("rechaza valores negativos", () => {
    expect(errorTarifas([{ desde: 1, hasta: 3, valor: -1 }])).toMatch(/positivos/);
  });

  it("rechaza un rango invertido", () => {
    expect(errorTarifas([{ desde: 8, hasta: 4, valor: 50000 }])).toMatch(/mayor o igual/);
  });

  it("rechaza rangos que se cruzan", () => {
    const filas = [
      { desde: 1, hasta: 5, valor: 50000 },
      { desde: 4, hasta: 8, valor: 45000 },
    ];
    expect(errorTarifas(filas)).toMatch(/se cruzan/);
  });
});

describe("conversiones de los campos", () => {
  it("horaCorta deja HH:MM", () => {
    expect(horaCorta("06:30:00")).toBe("06:30");
    expect(horaCorta(null)).toBe("");
  });

  it("aNumero y num convierten vacío en null", () => {
    expect(aNumero("")).toBeNull();
    expect(aNumero("12")).toBe(12);
    expect(num(undefined)).toBeNull();
    expect(num("3.5")).toBe(3.5);
  });

  it("vacio detecta textos en blanco", () => {
    expect(vacio("   ")).toBe(true);
    expect(vacio("Guacarí")).toBe(false);
    expect(vacio(0)).toBe(false);
  });

  it("nombreCorto quita el prefijo de nivel", () => {
    expect(nombreCorto("Nivel 2 - Moderado")).toBe("Moderado");
  });
});
