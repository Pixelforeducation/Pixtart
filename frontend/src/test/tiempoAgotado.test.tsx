// Matriz de «se acabó el tiempo»: en cada caso el veredicto debe ser malo y decirlo, sin importar
// lo que el jugador tuviera seleccionado o escrito. Reporte del autor (2026-12-14).
import { act, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { crearMock } from "../api/mock";
import { guardarToken } from "../api/sesion";
import { Jugar } from "../pages/Jugar";
import { renderCon } from "./utils";

beforeEach(() => { vi.useFakeTimers({ shouldAdvanceTime: true }); });
afterEach(() => { vi.useRealTimers(); });

async function agotar(antes?: (u: ReturnType<typeof userEvent.setup>) => Promise<void>) {
  guardarToken("t");
  const api = crearMock();
  const responder = vi.spyOn(api, "responder");
  renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
  const u = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
  await screen.findByRole("button", { name: /Clorofila/ });
  if (antes) await antes(u);
  await act(async () => { await vi.advanceTimersByTimeAsync(50_000); });
  return { responder };
}

describe("se acabó el tiempo (opción múltiple del nivel 100)", () => {
  it("sin tocar nada: veredicto malo, «Se acabó el tiempo», un solo envío con respuesta null", async () => {
    const { responder } = await agotar();
    expect(await screen.findByRole("heading", { name: "Se acabó el tiempo" })).toBeInTheDocument();
    // La mascota no dice «no pasa nada»: el tiempo agotado cuenta como error y cuesta vida.
    expect(screen.getByText(/Cuenta como error/)).toBeInTheDocument();
    expect(screen.queryByText(/No pasa nada/)).toBeNull();
    expect(responder).toHaveBeenCalledTimes(1);
    expect(responder.mock.calls[0][1].respuesta).toBeNull();
    expect(screen.queryByText("¡Correcto!")).toBeNull();
  });

  it("con la opción correcta seleccionada pero sin «Responder»: también es tiempo agotado", async () => {
    await agotar(async (u) => { await u.click(screen.getByRole("button", { name: /Clorofila/ })); });
    expect(await screen.findByRole("heading", { name: "Se acabó el tiempo" })).toBeInTheDocument();
    expect(screen.queryByText("¡Correcto!")).toBeNull();
  });

  it("la marca de progreso de esa pregunta queda como fallo", async () => {
    await agotar();
    await screen.findByRole("heading", { name: "Se acabó el tiempo" });
    const segmentos = document.querySelectorAll(".jg-progreso .jg-seg");
    expect(segmentos.length).toBeGreaterThan(0);
    expect(segmentos[0].classList.contains("jg-seg-mal")).toBe(true);
  });
});
