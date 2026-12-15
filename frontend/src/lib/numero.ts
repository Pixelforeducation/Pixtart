// Lectura de números escritos por una persona (decisión P10). Debe leer exactamente igual que
// `texto_a_numero` en backend/app/game/correccion.py; los dos se prueban con
// harness/fixtures/numeros.json.
const MENOS = /[−‒–﹣－]/g;
const INVISIBLES = /[­​-‏⁠-⁤﻿]/g;
const MILES_COMA = /^-?\d{1,3}(,\d{3})+(\.\d+)?$/;
const MILES_PUNTO = /^-?\d{1,3}(\.\d{3}){2,}(,\d+)?$/;
const NUMERO = /^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/;

export function textoANumero(texto: string): number | null {
  let t = texto.normalize("NFC").replace(INVISIBLES, "").replace(MENOS, "-").replace(/\s+/gu, "");
  if (!t) return null;
  if (t.includes(",") && t.includes(".")) {
    const decimal = t.lastIndexOf(",") > t.lastIndexOf(".") ? "," : ".";
    const miles = decimal === "," ? "." : ",";
    t = t.split(miles).join("").replace(decimal, ".");
  } else if (t.includes(",")) {
    t = MILES_COMA.test(t) ? t.split(",").join("") : t.replace(",", ".");
  } else if (MILES_PUNTO.test(t)) {
    t = t.split(".").join("");
  }
  if (!NUMERO.test(t)) return null;
  const v = Number(t);
  return Number.isFinite(v) ? v : null;
}

/** true si el texto tiene separadores y conviene mostrar cómo se leyó antes de enviar. */
export function lecturaAmbigua(texto: string): boolean {
  return /[.,\s  ]/.test(texto.trim());
}
