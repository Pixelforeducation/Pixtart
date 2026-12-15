import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { PreguntaJugable } from "../api";
import { Ordenar, PreguntaVista } from "../components/Pregunta";
import { Temporizador } from "../components/Temporizador";
import { Mascota } from "../components/Mascota";

const mc: PreguntaJugable = { id: 1, tipo: "multiple_choice", enunciado: "¿Qué pigmento?", opciones: ["Hemoglobina", "Clorofila", "Melanina"], dificultad: 2, tiempo_s: 30 };

describe("Pregunta de opción múltiple", () => {
  it("responde con el índice elegido", async () => {
    const onR = vi.fn();
    render(<PreguntaVista pregunta={mc} onResponder={onR} />);
    const u = userEvent.setup();
    expect(screen.getByRole("button", { name: "Responder" })).toBeDisabled();
    await u.click(screen.getByRole("button", { name: /Clorofila/ }));
    await u.click(screen.getByRole("button", { name: "Responder" }));
    expect(onR).toHaveBeenCalledWith(1);
  });

  it("la ayuda elimina una opción incorrecta", () => {
    render(<PreguntaVista pregunta={mc} onResponder={() => {}} ayudas={[{ tipo_ayuda: "eliminar_opcion", datos: { eliminar_opcion: 2 } }]} />);
    const elim = screen.getByRole("button", { name: /Melanina \(descartada/ });
    expect(elim).toBeDisabled();
    expect(elim).toHaveClass("eliminada");
    expect(screen.getByRole("button", { name: /Clorofila/ })).toBeEnabled();
  });

  it("tras el resultado marca la correcta y bloquea", async () => {
    render(<PreguntaVista pregunta={mc} onResponder={() => {}} resultado={{ correcta: false, respuesta_correcta: 1, explicacion: "", vidas: 9, mascota: null, xp_ganada: 0 }} />);
    expect(screen.getByRole("button", { name: /Clorofila/ })).toHaveClass("correcta");
    expect(screen.queryByRole("button", { name: "Responder" })).not.toBeInTheDocument();
  });
});

describe("Tipos de pregunta", () => {
  it.each([
    ["multiple_choice", ["Primera opción", "Segunda opción"], "Primera opción"],
    ["true_false", null, "Verdadero"],
    ["fill_text", null, "Tu respuesta"],
    ["fill_code", null, "Tu respuesta"],
    ["numeric", null, "Tu respuesta (número)"],
    ["ordering", ["Primer paso", "Segundo paso"], "Primer paso"],
    ["open", null, "Escribe tu respuesta o procedimiento"],
    ["math_problem", null, "Escribe tu respuesta o procedimiento"],
    ["proof", null, "Escribe tu respuesta o procedimiento"],
  ] as const)("muestra controles para %s", (tipo, opciones, control) => {
    const pregunta: PreguntaJugable = {
      id: `tipo-${tipo}`,
      tipo,
      enunciado: "Pregunta de prueba",
      opciones: opciones ? [...opciones] : null,
      dificultad: 1,
      tiempo_s: 30,
    };
    render(<PreguntaVista pregunta={pregunta} onResponder={() => {}} />);
    if (tipo === "ordering") {
      expect(screen.getByText(control)).toBeInTheDocument();
    } else if (tipo === "multiple_choice" || tipo === "true_false") {
      expect(screen.getByRole("button", { name: new RegExp(control) })).toBeInTheDocument();
    } else {
      expect(screen.getByLabelText(control)).toBeInTheDocument();
    }
    if (tipo !== "multiple_choice" && tipo !== "true_false") {
      expect(document.querySelector(".jg-respuesta-panel")).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Enviar respuesta" })).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Subir foto" })).toBeInTheDocument();
    }
  });

  it("explica cuando faltan opciones para preguntas que las necesitan", () => {
    const pregunta: PreguntaJugable = {
      id: "sin-opciones",
      tipo: "multiple_choice",
      enunciado: "Pregunta incompleta",
      opciones: [],
      dificultad: 1,
      tiempo_s: 30,
    };
    render(<PreguntaVista pregunta={pregunta} onResponder={() => {}} />);
    expect(screen.getByRole("alert")).toHaveTextContent("le faltan opciones");
    expect(screen.queryByRole("button", { name: "Responder" })).not.toBeInTheDocument();
  });

  it("permite enviar una respuesta abierta y después autoevaluarla", async () => {
    const onResponder = vi.fn();
    const pregunta: PreguntaJugable = {
      id: "abierta-enviar",
      tipo: "open",
      enunciado: "Explica tu respuesta.",
      opciones: null,
      dificultad: 1,
      tiempo_s: 30,
      explicacion: "Compara tu respuesta con este procedimiento.",
    };
    render(<PreguntaVista pregunta={pregunta} onResponder={onResponder} />);
    const user = userEvent.setup();
    const enviar = screen.getByRole("button", { name: "Enviar respuesta" });
    expect(enviar).toBeDisabled();
    await user.type(screen.getByLabelText("Escribe tu respuesta o procedimiento"), "Mi explicación");
    await user.click(enviar);
    expect(screen.getByText("Compara tu respuesta con este procedimiento.")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Sí, la tenía bien" }));
    expect(onResponder).toHaveBeenCalledWith(true);
  });
});

describe("Adjuntar foto en preguntas", () => {
  it.each(["fill_text", "fill_code", "numeric", "ordering", "open", "math_problem", "proof"] as const)(
    "muestra el recuadro de foto en %s",
    (tipo) => {
      const pregunta: PreguntaJugable = {
        id: `foto-${tipo}`,
        tipo,
        enunciado: "Resuelve el ejercicio.",
        opciones: tipo === "ordering" ? ["Primer paso", "Segundo paso"] : null,
        dificultad: 2,
        tiempo_s: 30,
        explicacion: "Explicación",
      };
      render(<PreguntaVista pregunta={pregunta} onResponder={() => {}} onRevisar={async () => ""} />);
      expect(screen.getByRole("button", { name: "Subir foto" })).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Enviar respuesta" })).toBeInTheDocument();
    },
  );

  it("permite pegar, previsualizar y enviar la foto para revisión", async () => {
    const pregunta: PreguntaJugable = {
      id: "abierta-foto",
      tipo: "open",
      enunciado: "Resuelve el ejercicio.",
      opciones: null,
      dificultad: 2,
      tiempo_s: 30,
      explicacion: "Explicación",
    };
    const imagen = new File([new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10])], "captura.png", {
      type: "image/png",
    });
    const onRevisar = vi.fn().mockResolvedValue("Buen procedimiento.");
    vi.stubGlobal("URL", {
      createObjectURL: vi.fn(() => "blob:foto"),
      revokeObjectURL: vi.fn(),
    });
    const { unmount } = render(<PreguntaVista pregunta={pregunta} onResponder={() => {}} onRevisar={onRevisar} />);
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Escribe tu respuesta o procedimiento"), "Mi solución");
    await user.click(screen.getByRole("button", { name: "Subir foto" }));
    const zona = document.querySelector(".jg-foto-zona");
    expect(zona).toHaveFocus();
    const pegar = new Event("paste", { bubbles: true, cancelable: true });
    Object.defineProperty(pegar, "clipboardData", {
      value: { items: [{ type: "image/png", getAsFile: () => imagen }] },
    });
    fireEvent(zona!, pegar);
    expect(await screen.findByAltText("Vista previa de la foto")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Enviar foto" }));
    expect(onRevisar).toHaveBeenCalledWith("Mi solución", imagen);
    expect(await screen.findByText("Buen procedimiento.")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    unmount();
    vi.unstubAllGlobals();
  });
});

describe("Ordenar", () => {
  it("se puede reordenar con teclado (botones y Alt+flechas)", async () => {
    const onR = vi.fn();
    render(<Ordenar id="orden" opciones={["A", "B", "C"]} colocados={[]} bloqueada={false} semilla="x" onResponder={onR} />);
    const u = userEvent.setup();
    const textos = () => screen.getAllByTestId("paso").map((li) => li.querySelector(".texto")!.textContent);
    const inicial = textos();
    await u.click(screen.getByRole("button", { name: `Bajar «${inicial[0]}»` }));
    expect(textos()).toEqual([inicial[1], inicial[0], inicial[2]]);
    screen.getByRole("button", { name: `Subir «${inicial[0]}»` }).focus();
    await u.keyboard("{Alt>}{ArrowUp}{/Alt}");
    expect(textos()).toEqual(inicial);
    await u.click(screen.getByRole("button", { name: "Enviar respuesta" }));
    expect(onR).toHaveBeenCalledWith(expect.any(Array));
  });

  it("la pista coloca el paso correcto primero sin bloquearlo", async () => {
    const onR = vi.fn();
    const { rerender } = render(
      <Ordenar id="orden" opciones={["A", "B", "C"]} colocados={[]} bloqueada={false} semilla="x" onResponder={onR} />,
    );
    const textos = () => screen.getAllByTestId("paso").map((li) => li.querySelector(".texto")!.textContent);
    const correcto = "C";

    rerender(
      <Ordenar id="orden" opciones={["A", "B", "C"]} colocados={[{ posicion: 0, indice: 2 }]}
        bloqueada={false} semilla="x" onResponder={onR} />,
    );
    await waitFor(() => expect(textos()[0]).toBe(correcto));

    await userEvent.click(screen.getByRole("button", { name: `Bajar «${correcto}»` }));
    expect(textos()).toEqual(["B", correcto, "A"]);
  });
});

describe("Temporizador", () => {
  it("cuenta hacia atrás y avisa una sola vez al agotarse", () => {
    vi.useFakeTimers();
    const onA = vi.fn();
    render(<Temporizador segundos={3} onAgotado={onA} clave={1} />);
    expect(screen.getByRole("timer")).toHaveAccessibleName("Tiempo restante 0:03");
    act(() => vi.advanceTimersByTime(1100));
    expect(screen.getByRole("timer")).toHaveAccessibleName("Tiempo restante 0:02");
    act(() => vi.advanceTimersByTime(3000));
    expect(onA).toHaveBeenCalledTimes(1);
    act(() => vi.advanceTimersByTime(3000));
    expect(onA).toHaveBeenCalledTimes(1);
    vi.useRealTimers();
  });

  it("se congela cuando no está activo", () => {
    vi.useFakeTimers();
    const onA = vi.fn();
    render(<Temporizador segundos={2} activo={false} onAgotado={onA} />);
    act(() => vi.advanceTimersByTime(5000));
    expect(onA).not.toHaveBeenCalled();
    expect(screen.getByRole("timer")).toHaveAccessibleName("Tiempo restante 0:02");
    vi.useRealTimers();
  });
});

describe("Mascota", () => {
  it("muerta muestra la cuenta regresiva hasta revive_en y avisa al revivir", () => {
    vi.useFakeTimers();
    const t0 = new Date("2026-11-24T12:00:00Z").getTime();
    vi.setSystemTime(t0);
    const onRevive = vi.fn();
    render(
      <Mascota onRevive={onRevive} onAyuda={() => {}}
        mascota={{ id: 1, especie: "crystal-owl", rareza: "rara", viva: false, revive_en: new Date(t0 + 20 * 60 * 1000).toISOString(), comida: 0, hambrienta: true, ayudas_restantes_nivel: 0 }} />,
    );
    expect(screen.getByRole("timer")).toHaveTextContent("Revive en 20:00");
    expect(screen.queryByRole("button", { name: /Ayuda/ })).not.toBeInTheDocument();
    act(() => vi.advanceTimersByTime(65 * 1000));
    expect(screen.getByRole("timer")).toHaveTextContent("Revive en 18:55");
    act(() => vi.advanceTimersByTime(19 * 60 * 1000));
    expect(onRevive).toHaveBeenCalledTimes(1);
    vi.useRealTimers();
  });

  it("viva muestra el botón de ayuda con las ayudas restantes", async () => {
    const onAyuda = vi.fn();
    render(<Mascota onAyuda={onAyuda} mascota={{ id: 1, especie: "ember-fox", rareza: "legendaria", viva: true, comida: 3, hambrienta: false, ayudas_restantes_nivel: 3 }} />);
    await userEvent.click(screen.getByRole("button", { name: "Ayuda (3)" }));
    expect(onAyuda).toHaveBeenCalled();
  });
});
