import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { crearMock } from "../api/mock";
import { guardarToken } from "../api/sesion";
import { Inicio } from "../pages/Inicio";
import { renderCon } from "./utils";

describe("Eliminar cursos", () => {
  it("pide confirmación y elimina el curso de la lista", async () => {
    guardarToken("t");
    const api = crearMock();
    const borrar = vi.spyOn(api, "borrarCurso");
    renderCon(<Inicio />, { api, ruta: "/", patron: "/" });
    const usuario = userEvent.setup();

    await userEvent.click(await screen.findByRole("button", { name: "Eliminar Fotosíntesis básica" }));
    expect(borrar).not.toHaveBeenCalled();
    expect(screen.getByRole("dialog", { name: "Eliminar Fotosíntesis básica" })).toBeInTheDocument();

    await usuario.click(screen.getByRole("button", { name: "Sí, eliminar" }));
    await waitFor(() => expect(borrar).toHaveBeenCalledWith(1));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Eliminar Fotosíntesis básica" })).not.toBeInTheDocument());
  });
});
