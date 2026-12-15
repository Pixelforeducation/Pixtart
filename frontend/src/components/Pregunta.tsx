import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from "react";
import { TIPOS_PREGUNTA, type Ayuda, type PreguntaJugable, type RespuestaPregunta, type ResultadoRespuesta, type TipoPregunta } from "../api";
import { FotoRespuesta } from "./FotoRespuesta";
import { lecturaAmbigua, textoANumero } from "../lib/numero";

export const ABIERTAS: TipoPregunta[] = ["open", "math_problem", "proof"];

/** Lee las ayudas recibidas en un formato cómodo. */
export function resumirAyudas(ayudas: Ayuda[]) {
  const eliminadas = new Set<number>();
  let revelar: string | null = null;
  let intervalo: [number, number] | null = null;
  const fijos: { posicion: number; indice: number }[] = [];
  let pista: string | null = null;
  for (const a of ayudas) {
    const d = a.datos as Record<string, unknown>;
    if (typeof d.eliminar_opcion === "number") eliminadas.add(d.eliminar_opcion);
    if (typeof d.revelar === "string") revelar = d.revelar;
    if (Array.isArray(d.intervalo)) intervalo = [Number(d.intervalo[0]), Number(d.intervalo[1])];
    if (d.fijar_paso && typeof d.fijar_paso === "object") fijos.push(d.fijar_paso as { posicion: number; indice: number });
    if (typeof d.pista === "string") pista = d.pista;
  }
  return { eliminadas, revelar, intervalo, fijos, pista };
}

interface Props {
  pregunta: PreguntaJugable;
  ayudas?: Ayuda[];
  resultado?: ResultadoRespuesta | null;
  onResponder: (r: RespuestaPregunta) => void;
  onRevisar?: (respuesta: string, imagen: File) => Promise<string>;
  enviando?: boolean;
  /** false cuando el enunciado lo muestra otro (p. ej. el globo del anfitrión en la escena). */
  mostrarEnunciado?: boolean;
}

export function PreguntaVista({ pregunta, ayudas = [], resultado = null, onResponder, onRevisar, enviando = false, mostrarEnunciado = true }: Props) {
  const ay = useMemo(() => resumirAyudas(ayudas), [ayudas]);
  const bloqueada = !!resultado || enviando;
  const titulo = useRef<HTMLParagraphElement>(null);
  useEffect(() => { if (mostrarEnunciado) titulo.current?.focus(); }, [pregunta.id, mostrarEnunciado]);
  const opcionesInvalidas =
    (pregunta.tipo === "multiple_choice" && !pregunta.opciones?.length) ||
    (pregunta.tipo === "ordering" && (pregunta.opciones?.length ?? 0) < 2);
  const tipoDesconocido = !(TIPOS_PREGUNTA as readonly string[]).includes(pregunta.tipo);

  return (
    <section aria-labelledby={`enun-${pregunta.id}`} className="jg-pregunta">
      <h2 className="sr-only">Pregunta</h2>
      {mostrarEnunciado && <p id={`enun-${pregunta.id}`} className="enunciado" ref={titulo} tabIndex={-1}>{pregunta.enunciado}</p>}
      {ay.pista && <p className="aviso jg-pista" role="status">Pista de tu mascota: {ay.pista}</p>}
      {enviando && !resultado && (
        <p className="aviso jg-enviando" role="status">⏸ Comprobando tu respuesta… el reloj está detenido.</p>
      )}
      {tipoDesconocido ? (
        <p className="error" role="alert">No se puede mostrar esta pregunta porque su tipo no es compatible.</p>
      ) : opcionesInvalidas ? (
        <p className="error" role="alert">
          No se puede mostrar esta pregunta porque le faltan opciones. Regresa al curso y revisa la pregunta.
        </p>
      ) : pregunta.tipo === "multiple_choice" && (
        <Opciones opciones={pregunta.opciones ?? []} eliminadas={ay.eliminadas} bloqueada={bloqueada}
          correcta={resultado ? (resultado.respuesta_correcta as number) : null} onResponder={(i) => onResponder(i)} />
      )}
      {!tipoDesconocido && !opcionesInvalidas && pregunta.tipo === "true_false" && (
        <Opciones opciones={["Verdadero", "Falso"]} eliminadas={ay.eliminadas} bloqueada={bloqueada} vf
          correcta={resultado ? (resultado.respuesta_correcta ? 0 : 1) : null} onResponder={(i) => onResponder(i === 0)} />
      )}
      {!tipoDesconocido && !opcionesInvalidas && (pregunta.tipo === "fill_text" || pregunta.tipo === "fill_code") && (
        <Completar codigo={pregunta.tipo === "fill_code"} revelar={ay.revelar} bloqueada={bloqueada}
          onResponder={onResponder} onRevisar={onRevisar} />
      )}
      {!tipoDesconocido && !opcionesInvalidas && pregunta.tipo === "numeric" && <Numerica intervalo={ay.intervalo} bloqueada={bloqueada}
        onResponder={onResponder} onRevisar={onRevisar} />}
      {!tipoDesconocido && !opcionesInvalidas && pregunta.tipo === "ordering" && (
        <Ordenar id={String(pregunta.id)} opciones={pregunta.opciones ?? []} fijos={ay.fijos} bloqueada={bloqueada}
          semilla={String(pregunta.id)} onResponder={onResponder} onRevisar={onRevisar} />
      )}
      {!tipoDesconocido && !opcionesInvalidas && ABIERTAS.includes(pregunta.tipo) && (
        <Abierta id={String(pregunta.id)} explicacion={pregunta.explicacion ?? null} bloqueada={bloqueada}
          onResponder={onResponder} onRevisar={onRevisar} />
      )}
    </section>
  );
}

/** ¿La tecla viene de un campo de texto? (entonces no es un atajo). */
export function esEscritura(t: EventTarget | null): boolean {
  const el = t as HTMLElement | null;
  return !!el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "SELECT" || el.isContentEditable);
}

function Opciones({ opciones, eliminadas, bloqueada, correcta, onResponder, vf = false }: {
  opciones: string[]; eliminadas: Set<number>; bloqueada: boolean; correcta: number | null; onResponder: (i: number) => void; vf?: boolean;
}) {
  const [sel, setSel] = useState<number | null>(null);
  const responderBtn = useRef<HTMLButtonElement>(null);
  const vistas = useRef<Set<number>>(new Set(eliminadas));
  // Las opciones recién descartadas por la ayuda se desvanecen con humo (solo la primera vez).
  const [nuevas, setNuevas] = useState<number[]>([]);
  useEffect(() => {
    const n = [...eliminadas].filter((i) => !vistas.current.has(i));
    eliminadas.forEach((i) => vistas.current.add(i));
    if (!n.length) { setNuevas([]); return; }
    setNuevas(n);
    const id = setTimeout(() => setNuevas([]), 1200);
    return () => clearTimeout(id);
  }, [eliminadas]);
  useEffect(() => { if (sel !== null && eliminadas.has(sel)) setSel(null); }, [eliminadas, sel]);

  // Atajos: 1–9 eligen la opción y llevan el foco a «Responder» (Enter confirma).
  useEffect(() => {
    if (bloqueada) return;
    const tecla = (e: globalThis.KeyboardEvent) => {
      if (e.altKey || e.ctrlKey || e.metaKey || esEscritura(e.target)) return;
      const n = Number(e.key);
      if (!Number.isInteger(n) || n < 1 || n > opciones.length || eliminadas.has(n - 1)) return;
      e.preventDefault();
      setSel(n - 1);
      setTimeout(() => responderBtn.current?.focus(), 0);
    };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [bloqueada, opciones.length, eliminadas]);

  const conResultado = correcta !== null;
  return (
    <>
      <ul className={`opciones jg-losetas ${vf ? "jg-vf" : ""} ${conResultado ? "jg-resuelta" : ""}`} role="list">
        {opciones.map((o, i) => {
          const elim = eliminadas.has(i);
          const clase = correcta === null ? "" : i === correcta ? "correcta" : i === sel ? "incorrecta" : "jg-apagada";
          return (
            <li key={i} style={{ ["--i" as string]: i }}>
              <button type="button" className={`jg-loseta ${elim ? "eliminada" : ""} ${nuevas.includes(i) ? "jg-humo" : ""} ${clase}`} aria-pressed={sel === i}
                disabled={elim || bloqueada} onClick={() => setSel(i)} aria-keyshortcuts={String(i + 1)}
                aria-label={elim ? `${o} (descartada por la ayuda)` : clase === "correcta" ? `${o} (respuesta correcta)` : clase === "incorrecta" ? `${o} (tu respuesta, incorrecta)` : undefined}>
                <span className="jg-tecla" aria-hidden="true">{i + 1}</span>
                <span className="jg-loseta-txt">{o}</span>
                {clase === "correcta" && <span className="jg-marca jg-marca-bien" aria-hidden="true">✓</span>}
                {clase === "incorrecta" && <span className="jg-marca jg-marca-mal" aria-hidden="true">✗</span>}
                {nuevas.includes(i) && <span className="jg-nube" aria-hidden="true"><i /><i /><i /><i /></span>}
              </button>
            </li>
          );
        })}
      </ul>
      {!bloqueada && (
        <p className="jg-acciones">
          <button ref={responderBtn} type="button" className="boton jg-responder" disabled={sel === null} onClick={() => sel !== null && onResponder(sel)}>Responder</button>
          <span className="jg-pista-teclas" aria-hidden="true">Teclas 1–{opciones.length} y Enter</span>
        </p>
      )}
    </>
  );
}

function Completar({ codigo, revelar, bloqueada, onResponder, onRevisar }: {
  codigo: boolean;
  revelar: string | null;
  bloqueada: boolean;
  onResponder: (r: string) => void;
  onRevisar?: (respuesta: string, imagen: File) => Promise<string>;
}) {
  const [v, setV] = useState("");
  return (
    <form className="jg-respuesta-panel" onSubmit={(e) => { e.preventDefault(); if (!bloqueada && v.trim()) onResponder(v.trim()); }}>
      <label htmlFor="resp-completar">Tu respuesta</label>
      <div className="jg-respuesta-fila">
        <input id="resp-completar" type="text" value={v} onChange={(e) => setV(e.target.value)} disabled={bloqueada}
          autoComplete="off" spellCheck={!codigo} style={codigo ? { fontFamily: "ui-monospace, monospace" } : undefined} />
        <div className="jg-acciones-respuesta">
          <button className="boton jg-responder" disabled={bloqueada || !v.trim()}>Enviar respuesta</button>
          <FotoRespuesta id={codigo ? "foto-codigo" : "foto-texto"} respuesta={v} bloqueada={bloqueada} onRevisar={onRevisar} />
        </div>
      </div>
      {revelar && <p className="ayuda-campo" role="status">Ayuda: empieza por «{revelar}»</p>}
    </form>
  );
}

function Numerica({ intervalo, bloqueada, onResponder, onRevisar }: {
  intervalo: [number, number] | null;
  bloqueada: boolean;
  onResponder: (r: number) => void;
  onRevisar?: (respuesta: string, imagen: File) => Promise<string>;
}) {
  const [v, setV] = useState("");
  const n = textoANumero(v);
  const okNum = n !== null;
  return (
    <form className="jg-respuesta-panel" onSubmit={(e) => { e.preventDefault(); if (!bloqueada && n !== null) onResponder(n); }}>
      <label htmlFor="resp-num">Tu respuesta (número)</label>
      <div className="jg-respuesta-fila">
        <input id="resp-num" type="text" inputMode="decimal" value={v} onChange={(e) => setV(e.target.value)} disabled={bloqueada} autoComplete="off" />
        <div className="jg-acciones-respuesta">
          <button className="boton jg-responder" disabled={bloqueada || !okNum}>Enviar respuesta</button>
          <FotoRespuesta id="foto-numerica" respuesta={v} bloqueada={bloqueada} onRevisar={onRevisar} />
        </div>
      </div>
      {v.trim() !== "" && (n === null
        ? <p className="ayuda-campo" role="status">Escribe solo un número, por ejemplo 3.5 o 1000.</p>
        : lecturaAmbigua(v) && <p className="ayuda-campo" role="status">Se enviará como {String(n)}</p>)}
      {intervalo && <p className="ayuda-campo" role="status">Ayuda: está entre {intervalo[0]} y {intervalo[1]}</p>}
    </form>
  );
}

function barajar(n: number, semilla: string): number[] {
  let h = 0;
  for (const c of semilla) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const a = Array.from({ length: n }, (_, i) => i);
  for (let i = n - 1; i > 0; i--) {
    h = (h * 1103515245 + 12345) >>> 0;
    const j = h % (i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  if (n > 1 && a.every((x, i) => x === i)) a.reverse();
  return a;
}

export function Ordenar({ id, opciones, fijos, bloqueada, semilla, onResponder, onRevisar }: {
  id: string;
  opciones: string[];
  fijos: { posicion: number; indice: number }[];
  bloqueada: boolean;
  semilla: string;
  onResponder: (r: number[]) => void;
  onRevisar?: (respuesta: string, imagen: File) => Promise<string>;
}) {
  const [orden, setOrden] = useState(() => barajar(opciones.length, semilla));
  const [arrastrando, setArrastrando] = useState<number | null>(null);
  const [anuncio, setAnuncio] = useState("");
  const posFijas = new Set(fijos.map((f) => f.posicion));

  useEffect(() => {
    if (!fijos.length) return;
    setOrden((o) => {
      const n = [...o];
      for (const f of fijos) {
        const actual = n.indexOf(f.indice);
        if (actual >= 0 && actual !== f.posicion) [n[actual], n[f.posicion]] = [n[f.posicion], n[actual]];
      }
      return n;
    });
  }, [fijos]);

  const mover = (de: number, a: number) => {
    if (a < 0 || a >= orden.length || de === a || posFijas.has(de) || posFijas.has(a) || bloqueada) return;
    const n = [...orden];
    const [x] = n.splice(de, 1);
    n.splice(a, 0, x);
    setOrden(n);
    setAnuncio(`«${opciones[x]}» movido a la posición ${a + 1}`);
  };
  const tecla = (e: KeyboardEvent, i: number) => {
    if (e.key === "ArrowUp" && e.altKey) { e.preventDefault(); mover(i, i - 1); }
    if (e.key === "ArrowDown" && e.altKey) { e.preventDefault(); mover(i, i + 1); }
  };

  return (
    <div className="jg-respuesta-panel jg-ordenar-panel">
      <p className="ayuda-campo" id="ordenar-instr">Arrastra los pasos o usa los botones ▲▼ (también Alt + flechas) para ordenarlos.</p>
      <ol className="orden-lista" aria-describedby="ordenar-instr">
        {orden.map((idx, i) => (
          <li key={idx} className={`orden-item ${arrastrando === i ? "arrastrando" : ""} ${posFijas.has(i) ? "fijo" : ""}`}
            draggable={!bloqueada && !posFijas.has(i)}
            onDragStart={() => setArrastrando(i)} onDragEnd={() => setArrastrando(null)}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => { e.preventDefault(); if (arrastrando !== null) mover(arrastrando, i); setArrastrando(null); }}
            onKeyDown={(e) => tecla(e, i)} data-testid="paso">
            <span className="num">{i + 1}</span>
            <span className="texto">{opciones[idx]}{posFijas.has(i) ? " (fijado por la ayuda)" : ""}</span>
            <button type="button" className="boton chico secundario" aria-label={`Subir «${opciones[idx]}»`} disabled={bloqueada || i === 0 || posFijas.has(i)} onClick={() => mover(i, i - 1)}>▲</button>
            <button type="button" className="boton chico secundario" aria-label={`Bajar «${opciones[idx]}»`} disabled={bloqueada || i === orden.length - 1 || posFijas.has(i)} onClick={() => mover(i, i + 1)}>▼</button>
          </li>
        ))}
      </ol>
      <p className="sr-only" aria-live="polite">{anuncio}</p>
      <div className="jg-acciones-respuesta">
        <button type="button" className="boton jg-responder" disabled={bloqueada} onClick={() => onResponder(orden)}>Enviar respuesta</button>
        <FotoRespuesta id={`foto-orden-${id}`} respuesta={orden.map((idx, i) => `${i + 1}. ${opciones[idx]}`).join("\n")}
          bloqueada={bloqueada} onRevisar={onRevisar} />
      </div>
    </div>
  );
}

function Abierta({ id, explicacion, bloqueada, onResponder, onRevisar }: {
  id: string;
  explicacion: string | null;
  bloqueada: boolean;
  onResponder: (r: boolean) => void;
  onRevisar?: (respuesta: string, imagen: File) => Promise<string>;
}) {
  const [texto, setTexto] = useState("");
  const [visto, setVisto] = useState(false);


  return (
    <div className="jg-abierta jg-respuesta-panel">
      <form onSubmit={(e) => { e.preventDefault(); if (!bloqueada && !visto && texto.trim()) setVisto(true); }}>
        <label htmlFor="resp-abierta">Escribe tu respuesta o procedimiento</label>
        <div className="jg-respuesta-fila">
          <textarea id="resp-abierta" value={texto} onChange={(e) => setTexto(e.target.value)}
            disabled={visto || bloqueada} rows={6}
            maxLength={12000}
            placeholder="Escribe aquí tu respuesta..." />
          <div className="jg-acciones-respuesta">
            <button type="submit" className="boton jg-responder" disabled={bloqueada || visto || !texto.trim()}>Enviar respuesta</button>
            <FotoRespuesta id={`foto-abierta-${id}`} respuesta={texto} bloqueada={bloqueada || visto}
              onRevisar={onRevisar} />
          </div>
        </div>
      </form>
      {!visto ? (
        <p className="ayuda-campo">Al enviar, compara tu respuesta con la explicación para autoevaluarte.</p>
      ) : (
        <div className="panel oscuro" style={{ marginTop: 12 }}>
          <h3>Explicación</h3>
          <p>{explicacion ?? "La explicación de referencia aparecerá al confirmar tu autoevaluación."}</p>
          {!bloqueada && (
            <>
              <p>Compárala con tu respuesta. ¿La tenías bien?</p>
              <div className="fila">
                <button type="button" className="boton" onClick={() => onResponder(true)}>Sí, la tenía bien</button>
                <button type="button" className="boton secundario" onClick={() => onResponder(false)}>No, me equivoqué</button>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
