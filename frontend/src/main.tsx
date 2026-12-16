import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { App } from "./App";
import { ProveedorApi, ProveedorEstado } from "./contexto";
import { instalarPuenteSonido } from "./efectos/puente";
import "./styles.css";
import { BASE_PUBLICA, publico } from "./publico";

instalarPuenteSonido();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter basename={BASE_PUBLICA.replace(/\/$/, "")} future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <ProveedorApi>
        <ProveedorEstado>
          <App />
        </ProveedorEstado>
      </ProveedorApi>
    </BrowserRouter>
  </StrictMode>,
);

if (import.meta.env.PROD && "serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register(publico("sw.js")).catch(() => {});
  });
}
