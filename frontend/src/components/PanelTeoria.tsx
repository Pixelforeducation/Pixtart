// F-018: teoría de un nivel o de una sección, con la plantilla del repositorio de estudio del autor
// (en una frase → diagrama → pasos siempre visibles; lo demás plegado para recordar antes de mirar).
// Todo el texto llega del curso: se muestra como texto, nunca como HTML.
import { useEffect, useId, useRef, useState } from "react";
import type { ConceptoTeoria } from "../api/tipos";

const CLAVE = (cursoId: string | number) => `pixtart.teoria.dominados.${cursoId}`;

function leerDominados(cursoId: string | number): Set<string> {
  try {
    const v = JSON.parse(localStorage.getItem(CLAVE(cursoId)) ?? "[]");
    return new Set(Array.isArray(v) ? v.map(String) : []);
  } catch {
    return new Set();
  }
}

// Los textos del curso pueden traer renglones (analogía «A ↔ B» por línea, respuesta modelo):
// se respetan sin interpretar nada.
const RENGLONES = { whiteSpace: "pre-line" } as const;

function Plegable({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <details className="teoria-plegable">
      <summary>{titulo}</summary>
      <div className="teoria-plegable-cuerpo">{children}</div>
    </details>
  );
}

export function TarjetaConcepto({ c, dominado, onDominado }: { c: ConceptoTeoria; dominado: boolean; onDominado: (v: boolean) => void }) {
  const id = useId();
  return (
    <article className={`teoria-concepto ${dominado ? "dominado" : ""}`} aria-labelledby={`${id}-t`}>
      <header className="teoria-cabeza">
        <h3 id={`${id}-t`}>{c.titulo}</h3>
        <span className="teoria-chips">
          {c.importancia ? <span className="teoria-chip">Importancia {c.importancia}/10</span> : null}
          {c.minutos ? <span className="teoria-chip">{c.minutos} min</span> : null}
        </span>
      </header>
      <p className="teoria-frase" style={RENGLONES}><strong>En una frase: </strong>{c.en_una_frase}</p>
      {c.diagrama && (
        <figure className="teoria-figura">
          <figcaption className="teoria-sub">Diagrama</figcaption>
          <pre className="teoria-diagrama">{c.diagrama}</pre>
        </figure>
      )}
      {c.pasos.length > 0 && (
        <>
          <h4 className="teoria-sub">Paso a paso</h4>
          <ol className="teoria-pasos">{c.pasos.map((p, i) => <li key={i}>{p}</li>)}</ol>
        </>
      )}
      {c.por_que && <Plegable titulo="¿Por qué existe?"><p style={RENGLONES}>{c.por_que}</p></Plegable>}
      {c.analogia && <Plegable titulo="Analogía"><p style={RENGLONES}>{c.analogia}</p></Plegable>}
      {c.costo && <Plegable titulo="Costo y contraste"><p style={RENGLONES}>{c.costo}</p></Plegable>}
      {c.trampas.length > 0 && (
        <Plegable titulo="Trampas de examen"><ul>{c.trampas.map((t, i) => <li key={i}>{t}</li>)}</ul></Plegable>
      )}
      {c.respuesta_modelo && <Plegable titulo="Respuesta modelo"><p style={RENGLONES}>{c.respuesta_modelo}</p></Plegable>}
      {c.ponte_a_prueba.length > 0 && (
        <Plegable titulo="Ponte a prueba"><ol>{c.ponte_a_prueba.map((t, i) => <li key={i}>{t}</li>)}</ol></Plegable>
      )}
      <label className="teoria-dominado">
        <input type="checkbox" checked={dominado} onChange={(e) => onDominado(e.target.checked)} /> Lo domino
      </label>
    </article>
  );
}

interface Props {
  cursoId: string | number;
  /** Qué se está viendo: «Nivel: X» o «Sección: Y». */
  titulo: string;
  conceptos: ConceptoTeoria[];
  onCerrar: () => void;
  /** Si viene, el panel ofrece entrar al nivel después de leer. */
  onJugar?: () => void;
}

export function PanelTeoria({ cursoId, titulo, conceptos, onCerrar, onJugar }: Props) {
  const [dominados, setDominados] = useState(() => leerDominados(cursoId));
  const id = useId();
  const cabeza = useRef<HTMLHeadingElement>(null);
  useEffect(() => { cabeza.current?.focus(); }, []);
  useEffect(() => {
    const tecla = (e: KeyboardEvent) => { if (e.key === "Escape") onCerrar(); };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [onCerrar]);
  const marcar = (cid: string, v: boolean) => {
    setDominados((prev) => {
      const n = new Set(prev);
      if (v) n.add(cid); else n.delete(cid);
      try { localStorage.setItem(CLAVE(cursoId), JSON.stringify([...n])); } catch { /* modo privado */ }
      return n;
    });
  };
  const hechos = conceptos.filter((c) => dominados.has(c.id)).length;
  return (
    <div className="velo-dialogo" onClick={onCerrar}>
      <div className="panel pergamino dialogo-teoria" role="dialog" aria-modal="true" aria-labelledby={`${id}-h`} onClick={(e) => e.stopPropagation()}>
        <header className="teoria-barra">
          <div>
            <span className="teoria-kicker">Teoría · {hechos}/{conceptos.length} dominados</span>
            <h2 id={`${id}-h`} ref={cabeza} tabIndex={-1}>{titulo}</h2>
          </div>
          <button type="button" className="boton chico secundario" onClick={onCerrar} aria-label="Cerrar la teoría">✕</button>
        </header>
        <div className="teoria-lista">
          {conceptos.map((c) => (
            <TarjetaConcepto key={c.id} c={c} dominado={dominados.has(c.id)} onDominado={(v) => marcar(c.id, v)} />
          ))}
        </div>
        <footer className="teoria-pie">
          {onJugar ? (
            <>
              <button type="button" className="boton chico secundario" onClick={onCerrar}>Ahora no</button>
              <button type="button" className="boton" onClick={onJugar}>¡Jugar el nivel!</button>
            </>
          ) : (
            <button type="button" className="boton" onClick={onCerrar}>Listo</button>
          )}
        </footer>
      </div>
    </div>
  );
}
