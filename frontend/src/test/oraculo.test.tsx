// Oráculo de la interfaz: lo que el jugador escribe llega tal cual quiso decirlo, y el color
// sale solo del veredicto del servidor. Ver harness/quality/TEST-STRATEGY.md (reglas O1 y O2)
// y harness/quality/BUG-REGISTRY.md. Los bugs confirmados usan `it.fails`: el test empieza a
// fallar cuando alguien arregla el bug sin actualizar el registro.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { PreguntaJugable } from "../api";
import { PreguntaVista } from "../components/Pregunta";

const num: PreguntaJugable = { id: 7, tipo: "numeric", enunciado: "¿Cuánto?", dificultad: 2, tiempo_s: 30 };
const mc: PreguntaJugable = { id: 8, tipo: "multiple_choice", enunciado: "¿Cuál?", opciones: ["A", "B", "C"], dificultad: 2, tiempo_s: 30 };

async function enviarNumero(texto: string) {
  const onR = vi.fn();
  render(<PreguntaVista pregunta={num} onResponder={onR} />);
  const u = userEvent.setup();
  await u.type(screen.getByLabelText("Tu respuesta (número)"), texto);
  await u.click(screen.getByRole("button", { name: "Enviar respuesta" }));
  return onR;
}

describe("Numérica: lo escrito llega con el valor que el jugador quiso", () => {
  it.each([["3.5", 3.5], ["3,5", 3.5], ["-2", -2], ["1000", 1000], ["1,000", 1000], ["\u22122", -2]])("«%s» se envía como %s", async (texto, valor) => {
    expect(await enviarNumero(texto)).toHaveBeenCalledWith(valor);
  });

  it("BUG-001 (arreglado): «1,000» se envía como 1000 y la pantalla dice cómo lo leyó", async () => {
    const onR = await enviarNumero("1,000");
    expect(onR).toHaveBeenCalledWith(1000);
    expect(onR).not.toHaveBeenCalledWith(1);
    // Sin separadores: el aviso debe desambiguar, no repetir lo que se escribió.
    expect(screen.getByText("Se enviará como 1000")).toBeTruthy();
  });

  it("«3,5» avisa que se enviará como 3.5", async () => {
    await enviarNumero("3,5");
    expect(screen.getByText("Se enviará como 3.5")).toBeTruthy();
  });

  it("un texto que no es número no se envía y lo explica", async () => {
    const onR = await enviarNumero("1/2");
    expect(onR).not.toHaveBeenCalled();
    expect(screen.getByText(/Escribe solo un número/)).toBeTruthy();
  });
});

describe("Opción múltiple: el color sale del veredicto del servidor", () => {
  const veredicto = (correcta: boolean, respuesta_correcta: number) =>
    ({ correcta, respuesta_correcta, explicacion: "", vidas: 10, mascota: null, xp_ganada: 0 });

  it("la opción que el servidor da por correcta se pinta como correcta y ninguna como incorrecta si acertó", async () => {
    const { rerender } = render(<PreguntaVista pregunta={mc} onResponder={() => {}} />);
    const u = userEvent.setup();
    await u.click(screen.getByRole("button", { name: /^1\s*B|B$/ }));
    rerender(<PreguntaVista pregunta={mc} onResponder={() => {}} resultado={veredicto(true, 1)} />);
    expect(screen.getByRole("button", { name: /B/ })).toHaveClass("correcta");
    expect(document.querySelectorAll(".incorrecta")).toHaveLength(0);
  });
});

describe("El veredicto no depende solo del color (WCAG 1.4.1)", () => {
  it("cada opción resuelta tiene marca visible y nombre accesible con el veredicto", async () => {
    const { rerender } = render(<PreguntaVista pregunta={mc} onResponder={() => {}} />);
    const u = userEvent.setup();
    await u.click(screen.getByRole("button", { name: /^1\s*A|A$/ }));
    rerender(<PreguntaVista pregunta={mc} onResponder={() => {}}
      resultado={{ correcta: false, respuesta_correcta: 1, explicacion: "", vidas: 9, mascota: null, xp_ganada: 0 }} />);
    expect(screen.getByRole("button", { name: "B (respuesta correcta)" })).toHaveTextContent("✓");
    expect(screen.getByRole("button", { name: "A (tu respuesta, incorrecta)" })).toHaveTextContent("✗");
  });
});

describe("Ordenar: el orden que ve el jugador llega con los índices que el servidor espera", () => {
  it("ordenar por texto y enviar da la clave correcta aunque la pantalla baraje", async () => {
    const { corregirLocal } = await import("../lib/correccion");
    // Servidas así; el orden correcto es «uno, dos, tres» → índices [1, 2, 0].
    const ord: PreguntaJugable = { id: 9, tipo: "ordering", enunciado: "Ordena", opciones: ["tres", "uno", "dos"], dificultad: 2, tiempo_s: 30 };
    const onR = vi.fn();
    render(<PreguntaVista pregunta={ord} onResponder={onR} />);
    const u = userEvent.setup();
    const textos = () => screen.getAllByTestId("paso").map((li) => li.querySelector(".texto")!.textContent);
    for (const [pos, palabra] of ["uno", "dos", "tres"].entries()) {
      while (textos().indexOf(palabra) > pos) await u.click(screen.getByRole("button", { name: `Subir «${palabra}»` }));
    }
    expect(textos()).toEqual(["uno", "dos", "tres"]);
    await u.click(screen.getByRole("button", { name: "Enviar respuesta" }));
    expect(onR).toHaveBeenCalledWith([1, 2, 0]);
    expect(corregirLocal("ordering", [1, 2, 0], onR.mock.calls[0][0])).toBe(true);
  });
});
