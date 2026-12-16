/**
 * URL de un archivo de `public/` respetando la base de Vite (`base`).
 * En local y en Docker la base es "/"; en GitHub Pages es "/<repo>/".
 */
export const BASE_PUBLICA: string = import.meta.env.BASE_URL ?? "/";

export function publico(ruta: string): string {
  return BASE_PUBLICA + ruta.replace(/^\/+/, "");
}
