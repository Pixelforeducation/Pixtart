// Misma tabla que el backend (harness/fixtures/numeros.json): si una regla cambia sin la otra,
// fallan las dos suites.
import { describe, expect, it } from "vitest";
import tabla from "../../../harness/fixtures/numeros.json";
import { textoANumero } from "../lib/numero";

describe("textoANumero lee igual que el backend", () => {
  it.each(tabla.casos as [string, number | null][])("«%s» → %s", (texto, valor) => {
    const v = textoANumero(texto);
    if (valor === null) expect(v).toBeNull();
    else expect(v).toBeCloseTo(valor, 9);
  });
});
