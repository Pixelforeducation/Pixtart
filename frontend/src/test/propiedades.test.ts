// Pruebas por propiedades (fast-check): lo que el navegador formatea en cualquier idioma se lee de
// vuelta con el mismo valor (ida y vuelta, regla O3 de harness/quality/TEST-STRATEGY.md).
import fc from "fast-check";
import { describe, expect, it } from "vitest";
import { corregirLocal } from "../lib/correccion";
import { textoANumero } from "../lib/numero";

const centavos = fc.integer({ min: -1e11, max: 1e11 });

describe("textoANumero: ida y vuelta con el formato de cada país", () => {
  for (const locale of ["es-MX", "en-US", "de-DE", "fr-FR", "es-ES"]) {
    it(`lee lo que escribe ${locale} con 2 decimales`, () => {
      const f = new Intl.NumberFormat(locale, { minimumFractionDigits: 2, maximumFractionDigits: 2, useGrouping: "always" as never });
      fc.assert(fc.property(centavos, (c) => {
        const v = c / 100;
        expect(textoANumero(f.format(v))).toBeCloseTo(v, 6);
      }));
    });
  }
});

describe("corregirLocal: las variantes de la clave son correctas", () => {
  const palabra = fc.stringMatching(/^[a-záéíóúüñ]{1,10}$/);
  it("mayúsculas, puntuación final y espacios no cambian el veredicto", () => {
    fc.assert(fc.property(fc.array(palabra, { minLength: 1, maxLength: 3 }), fc.constantFrom("", ".", "!", "?"), (ps, fin) => {
      const clave = ps.join(" ");
      expect(corregirLocal("fill_text", [clave], `  ${clave.toUpperCase()}${fin} `)).toBe(true);
    }));
  });
});
