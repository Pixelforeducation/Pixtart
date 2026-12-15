// El modo simulado califica igual que el servidor: misma tabla que el backend.
import { describe, expect, it } from "vitest";
import tabla from "../../../harness/fixtures/correccion.json";
import { corregirLocal } from "../lib/correccion";

type Caso = [string, unknown, number | null, unknown, boolean];

describe("corregirLocal califica igual que backend/app/game/correccion.py", () => {
  it.each(tabla.casos as Caso[])("%s clave=%j dada=%j → %s", (tipo, clave, tol, dada, esperado) => {
    expect(corregirLocal(tipo, clave, dada, tol)).toBe(esperado);
  });
});
