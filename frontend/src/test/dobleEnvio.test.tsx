// BUG-006: dos disparos de «responder» en el mismo instante (clic + Enter, o clic justo cuando el
// temporizador se agota) no deben mandar dos POST ni mostrar un error rojo junto a un acierto.
// Ver harness/quality/BUG-REGISTRY.md.
import { act, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { crearMock } from "../api/mock";
import { guardarToken } from "../api/sesion";
import { Jugar } from "../pages/Jugar";
import { renderCon } from "./utils";

describe("BUG-006: doble envío", () => {
  it("dos clics en el mismo instante mandan un solo POST y no muestran error", async () => {
    guardarToken("t");
    const api = crearMock();
    const original = api.responder.bind(api);
    const responder = vi.fn(async (...a: Parameters<typeof api.responder>) => {
      await new Promise((r) => setTimeout(r, 30)); // red lenta
      return original(...a);
    });
    api.responder = responder;
    renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Clorofila/ }));
    const boton = screen.getByRole("button", { name: "Responder" });
    await act(async () => { boton.click(); boton.click(); });
    expect(await screen.findByText("¡Correcto!")).toBeInTheDocument();
    expect(responder).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("alert")).toBeNull();
  });
});
