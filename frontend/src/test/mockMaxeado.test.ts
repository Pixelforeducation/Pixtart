import { describe, expect, it } from "vitest";
import { crearMock } from "../api/mock";

const pdf = new File(["%PDF-1.4"], "apuntes.pdf", { type: "application/pdf" });

describe("perfil mock maxeado", () => {
  it("inicia con recursos, mascotas, paletas y jefes desbloqueados", async () => {
    const api = crearMock({ perfilMaxeado: true });
    const estado = await api.estado();
    expect(estado).toMatchObject({ monedas: 100000, vidas: 100000, xp_color: 100000 });
    expect(estado.paletas_desbloqueadas.length).toBeGreaterThan(3);
    expect(estado.inventario.filter((item) => item.item_id.startsWith("mascota_"))).toHaveLength(8);

    const camino = await api.camino(1);
    const jefes = camino.secciones.flatMap((seccion) => seccion.niveles).filter((nivel) => nivel.tipo === "final");
    expect(jefes).toHaveLength(3);
    expect(jefes.every((jefe) => jefe.estado === "disponible")).toBe(true);
  });

  it("crea preguntas simuladas con los tipos pedidos y cita los PDFs elegidos", async () => {
    const api = crearMock({ perfilMaxeado: true });
    const { curso_id } = await api.crearCurso([pdf], {
      titulo: "Probabilidad",
      num_preguntas: 6,
      dificultad: 3,
      tipos: ["numeric", "open", "fill_text"],
      instrucciones: "Usa las listas adjuntas.",
      repaso: "leitner",
    });
    const curso = await api.curso(curso_id);
    const preguntas = curso.secciones.flatMap((seccion) => seccion.niveles.flatMap((nivel) => nivel.preguntas));

    expect(preguntas.map((pregunta) => pregunta.tipo)).toEqual([
      "numeric", "open", "fill_text", "numeric", "open", "fill_text",
    ]);
    expect(preguntas.every((pregunta) => pregunta.fuente_documento === "apuntes.pdf")).toBe(true);
    expect(preguntas.every((pregunta) => pregunta.enunciado.includes("ejemplo"))).toBe(true);
  });
});
