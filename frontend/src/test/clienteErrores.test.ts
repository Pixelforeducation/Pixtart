// BUG-009: si el servidor responde algo que no es JSON (500 «Internal Server Error», un proxy
// caído con HTML), la pantalla mostraba «Unexpected token 'I'... is not valid JSON».
import { afterEach, describe, expect, it, vi } from "vitest";
import { apiHttp, ErrorApi } from "../api/cliente";

afterEach(() => vi.unstubAllGlobals());

const responder = (estado: number, texto: string) =>
  vi.stubGlobal("fetch", vi.fn(async () => new Response(texto, { status: estado })));

describe("BUG-009: errores del servidor que no son JSON", () => {
  it.each([
    [500, "Internal Server Error"],
    [502, "<html><body>Bad Gateway</body></html>"],
  ])("%s «%s» da un mensaje en español, no un error de JSON", async (estado, texto) => {
    responder(estado, texto);
    const e = await apiHttp.iniciarNivel("n1").catch((x) => x);
    expect(e).toBeInstanceOf(ErrorApi);
    expect(e.estado).toBe(estado);
    expect(e.message).not.toMatch(/JSON|token/i);
    expect(e.message).toMatch(/servidor/i);
  });

  it("el detalle JSON del servidor se sigue mostrando", async () => {
    responder(409, JSON.stringify({ detail: "Ese nivel aún está bloqueado." }));
    await expect(apiHttp.iniciarNivel("n1")).rejects.toThrow("Ese nivel aún está bloqueado.");
  });
});
