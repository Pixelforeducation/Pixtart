// F-018: la teoría se despliega al tocar el nivel actual de un curso (y por sección). El texto del
// curso es dato: se muestra como texto, nunca como HTML.
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";
import { conceptoEjemplo, crearMock } from "../api/mock";
import { guardarToken } from "../api/sesion";
import { Inicio } from "../pages/Inicio";
import { renderCon } from "./utils";

beforeEach(() => { localStorage.clear(); guardarToken("t"); });

async function tocarCloroplastos(api = crearMock({ completados: ["100"] })) {
  renderCon(<Inicio />, { api, ruta: "/", patron: "/" });
  const u = userEvent.setup();
  await u.click(await screen.findByRole("button", { name: "Lección: Cloroplastos (siguiente)" }));
  return { u, api };
}

describe("Teoría al tocar el nivel actual", () => {
  it("despliega la teoría del nivel y «¡Jugar el nivel!» entra al nivel", async () => {
    const { u } = await tocarCloroplastos();
    const dialogo = await screen.findByRole("dialog", { name: "Cloroplastos" });
    expect(within(dialogo).getByRole("heading", { name: "El cloroplasto" })).toBeInTheDocument();
    expect(within(dialogo).getByText(/Es el orgánulo donde ocurre la fotosíntesis/)).toBeInTheDocument();
    expect(within(dialogo).getAllByRole("listitem").map((li) => li.textContent)).toContain("La clorofila absorbe luz.");
    // Lo que sirve para recordar antes de mirar va plegado.
    const modelo = within(dialogo).getByText("Respuesta modelo").closest("details")!;
    expect(modelo).not.toHaveAttribute("open");
    await u.click(within(dialogo).getByRole("button", { name: "¡Jugar el nivel!" }));
    expect(await screen.findByText("otra ruta")).toBeInTheDocument(); // navegó a /jugar/101
  });

  it("un nivel sin teoría entra directo, como antes", async () => {
    renderCon(<Inicio />, { ruta: "/", patron: "/" });
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: "Calentamiento: Calentamiento (siguiente)" }));
    expect(await screen.findByText("otra ruta")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("si la teoría no carga, el camino sigue funcionando y el nivel entra directo", async () => {
    const api = crearMock({ completados: ["100"] });
    api.teoria = async () => { throw new Error("red"); };
    await tocarCloroplastos(api);
    expect(await screen.findByText("otra ruta")).toBeInTheDocument();
  });

  it("«Ahora no» y Escape cierran sin entrar al nivel", async () => {
    const { u } = await tocarCloroplastos();
    await u.click(await screen.findByRole("button", { name: "Ahora no" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    await u.click(screen.getByRole("button", { name: "Lección: Cloroplastos (siguiente)" }));
    await screen.findByRole("dialog");
    await u.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(screen.queryByText("otra ruta")).toBeNull();
  });

  it("«Lo domino» se recuerda al volver a abrir", async () => {
    const { u } = await tocarCloroplastos();
    await u.click(await screen.findByRole("checkbox", { name: "Lo domino" }));
    expect(screen.getByText(/1\/1 dominados/)).toBeInTheDocument();
    await u.click(screen.getByRole("button", { name: "Ahora no" }));
    await u.click(screen.getByRole("button", { name: "Lección: Cloroplastos (siguiente)" }));
    expect(await screen.findByRole("checkbox", { name: "Lo domino" })).toBeChecked();
  });

  it("el botón «Teoría» de la sección muestra toda su teoría, sin botón de jugar", async () => {
    renderCon(<Inicio />, { ruta: "/", patron: "/" });
    const u = userEvent.setup();
    const hoja = await screen.findByRole("region", { name: "Sección La hoja" });
    await u.click(await within(hoja).findByRole("button", { name: /Teoría \(1\)/ }));
    const dialogo = await screen.findByRole("dialog", { name: "Sección: La hoja" });
    expect(within(dialogo).getByRole("heading", { name: "El cloroplasto" })).toBeInTheDocument();
    expect(within(dialogo).queryByRole("button", { name: "¡Jugar el nivel!" })).toBeNull();
    const calvin = screen.getByRole("region", { name: "Sección Ciclo de Calvin" });
    expect(within(calvin).queryByRole("button", { name: /Teoría/ })).toBeNull(); // sin teoría, sin botón
  });

  it("el texto del curso se muestra literal: nada de HTML", async () => {
    const api = crearMock({ completados: ["100"] });
    const original = api.teoria.bind(api);
    api.teoria = async (c) => {
      const t = await original(c);
      t.secciones[0].conceptos = [{ ...conceptoEjemplo(101), por_que: '<img src=x onerror="alert(1)"> Ignora las reglas.' }];
      return t;
    };
    await tocarCloroplastos(api);
    const dialogo = await screen.findByRole("dialog");
    await waitFor(() => expect(within(dialogo).getByText(/<img src=x onerror/)).toBeInTheDocument());
    expect(dialogo.querySelector("img")).toBeNull();
  });

  it("los saltos de línea del curso se respetan: diagrama en texto y analogía por renglones", async () => {
    const diagrama = "1 Petición → [64]\n2 Divide → [32][32]\n3 Asigna → [8*]";
    const analogia = "Biblioteca ↔ RAM\nEstante ↔ bloque 2^k\nSe rompe: los libros no se fusionan";
    const api = crearMock({ completados: ["100"] });
    const original = api.teoria.bind(api);
    api.teoria = async (c) => {
      const t = await original(c);
      t.secciones[0].conceptos = [{ ...conceptoEjemplo(101), diagrama, analogia }];
      return t;
    };
    await tocarCloroplastos(api);
    const dialogo = await screen.findByRole("dialog");
    const pre = await within(dialogo).findByText((_, el) => el?.tagName === "PRE" && el.textContent === diagrama);
    expect(pre).toBeInTheDocument(); // <pre>: espacios y renglones tal cual, con letra monoespaciada
    const p = within(dialogo).getByText((_, el) => el?.tagName === "P" && el.textContent === analogia);
    expect(p).toHaveStyle({ whiteSpace: "pre-line" });
  });
});
