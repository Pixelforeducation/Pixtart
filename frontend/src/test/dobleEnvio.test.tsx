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

describe("BUG-010: el tiempo de cada pregunta empieza cuando se muestra", () => {
  it("avisa «mostrar» una vez por pregunta, también después de leer la explicación", async () => {
    guardarToken("t");
    const api = crearMock();
    const mostrar = vi.spyOn(api, "mostrarPregunta");
    renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Clorofila/ }));
    expect(mostrar).toHaveBeenCalledTimes(1);
    const primera = mostrar.mock.calls[0][1];
    await u.click(screen.getByRole("button", { name: "Responder" }));
    expect(await screen.findByText("¡Correcto!")).toBeInTheDocument();
    expect(mostrar).toHaveBeenCalledTimes(1); // ver el veredicto no reinicia nada
    await u.click(screen.getByRole("button", { name: "Siguiente" }));
    await screen.findByRole("button", { name: /Falso/ });
    expect(mostrar).toHaveBeenCalledTimes(2);
    expect(mostrar.mock.calls[1][1]).not.toBe(primera);
  });
});

describe("BUG-012: una respuesta buena calificada por tiempo no se ve como «Incorrecto»", () => {
  it("si el servidor dice tiempo_agotado, el cuadro dice «Se acabó el tiempo»", async () => {
    guardarToken("t");
    const api = crearMock();
    const original = api.responder.bind(api);
    api.responder = async (iid, cuerpo) => ({ ...(await original(iid, cuerpo)), correcta: false, tiempo_agotado: true, xp_ganada: 0 });
    renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Clorofila/ }));
    await u.click(screen.getByRole("button", { name: "Responder" }));
    const estado = await screen.findByRole("heading", { name: "Se acabó el tiempo" });
    expect(estado).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /Incorrecto/ })).not.toBeInTheDocument();
  });
});

describe("BUG-016: la respuesta no se adelanta al aviso «mostrar»", () => {
  it("si «mostrar» sigue en camino, la respuesta espera a que termine", async () => {
    guardarToken("t");
    const api = crearMock();
    const orden: string[] = [];
    const mostrarOriginal = api.mostrarPregunta.bind(api);
    api.mostrarPregunta = async (i, p) => {
      orden.push("mostrar:inicio");
      await new Promise((r) => setTimeout(r, 150)); // base lejana
      await mostrarOriginal(i, p);
      orden.push("mostrar:fin");
    };
    const responderOriginal = api.responder.bind(api);
    api.responder = async (...a) => { orden.push("responder"); return responderOriginal(...a); };
    renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Clorofila/ }));
    await u.click(screen.getByRole("button", { name: "Responder" }));
    expect(await screen.findByText("¡Correcto!")).toBeInTheDocument();
    expect(orden).toEqual(["mostrar:inicio", "mostrar:fin", "responder"]);
  });
});

describe("Mientras se envía, la pantalla dice que el reloj está detenido", () => {
  it("con una red lenta aparece el aviso y se va al llegar el veredicto", async () => {
    guardarToken("t");
    const api = crearMock();
    const original = api.responder.bind(api);
    api.responder = async (...a) => { await new Promise((r) => setTimeout(r, 200)); return original(...a); };
    renderCon(<Jugar />, { api, ruta: "/jugar/100?curso=1", patron: "/jugar/:nivelId" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Clorofila/ }));
    await u.click(screen.getByRole("button", { name: "Responder" }));
    expect(await screen.findByText(/el reloj está detenido/)).toBeInTheDocument();
    expect(await screen.findByText("¡Correcto!")).toBeInTheDocument();
    expect(screen.queryByText(/el reloj está detenido/)).toBeNull();
  });
});
