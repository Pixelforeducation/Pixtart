// Calificación local para el modo simulado y la demo del nivel final. Debe calificar igual que
// backend/app/game/correccion.py: ambos se prueban con harness/fixtures/correccion.json.
// En el juego real la UI NUNCA usa esto para decidir el color (regla O2): manda el servidor.
import { textoANumero } from "./numero";

const INVISIBLES = /\p{Cf}/gu;
const COMILLAS_SIMPLES = /[‘’‚‛′´]/g;
const COMILLAS_DOBLES = /[“”„‟«»]/g;
const PUNTUACION_BORDE = /^[.,;:!?¡¿…\s]+|[.,;:!?¡¿…\s]+$/g;
const OPERADOR = /\s*([=+\-*/<>!&|,;:()[\]{}%^~?.])\s*/g;
const EPSILON = 1e-9;

function limpiar(t: string): string {
  return t.normalize("NFC").replace(INVISIBLES, "").replace(COMILLAS_SIMPLES, "'").replace(COMILLAS_DOBLES, '"')
    .split(/\s+/u).filter(Boolean).join(" ");
}

/** Quita acentos y diéresis; la ñ se conserva (año ≠ ano). */
export function quitarAcentos(t: string): string {
  return Array.from(t).map((c) => (c === "ñ" || c === "Ñ" ? c : c.normalize("NFD").replace(/\p{Mn}/gu, ""))).join("");
}

const formaTexto = (t: string) => quitarAcentos(limpiar(t).toLocaleLowerCase("und")).replace(PUNTUACION_BORDE, "");
const formaCodigo = (t: string) => limpiar(t).replace(OPERADOR, "$1");

function aNumero(x: unknown): number | null {
  if (typeof x === "number") return Number.isFinite(x) ? x : null;
  if (typeof x === "string") return textoANumero(x);
  return null;
}

const esEntero = (x: unknown): x is number => typeof x === "number" && Number.isInteger(x);

export function corregirLocal(tipo: string, clave: unknown, respuesta: unknown, tolerancia?: number | null): boolean {
  if (respuesta === null || respuesta === undefined) return false;
  switch (tipo) {
    case "multiple_choice":
      return esEntero(respuesta) && respuesta === clave;
    case "true_false":
      return typeof respuesta === "boolean" && respuesta === clave;
    case "fill_text":
    case "fill_code": {
      if (typeof respuesta !== "string" || !Array.isArray(clave)) return false;
      const forma = tipo === "fill_text" ? formaTexto : formaCodigo;
      const dada = forma(respuesta);
      return dada !== "" && clave.some((a) => forma(String(a)) === dada);
    }
    case "numeric": {
      const d = aNumero(respuesta), c = aNumero(clave);
      if (d === null || c === null) return false;
      return Math.abs(d - c) <= (tolerancia ?? 0) + EPSILON;
    }
    case "ordering":
      return Array.isArray(respuesta) && Array.isArray(clave) && respuesta.length === clave.length
        && respuesta.every((x, i) => esEntero(x) && x === clave[i]);
    default:
      return respuesta === true; // autoevaluación
  }
}
