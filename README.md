# Pixtart

## Demo pública

Puedes probar el juego sin instalar ni clonar el repositorio:

**https://pixelforeducation.github.io/Pixtart/**

La demo usa datos simulados en el navegador. Los cambios y el progreso se reinician al recargar la página;
no requiere cuenta, backend ni base de datos. El despliegue se actualiza automáticamente al hacer push a `main`.

### 1. Requisitos
- [Git](https://git-scm.com/)
- [Docker](https://docs.docker.com/get-docker/) con Docker Compose (en Windows y Mac viene con Docker Desktop)
- Acceso por SSH a GitHub ([cómo agregar una llave SSH](https://docs.github.com/es/authentication/connecting-to-github-with-ssh))

### 2. Clonar el repositorio
```bash
git clone git@github.com:Pixelforeducation/Pixtart.git
cd Pixtart
```

### 3. Crear el archivo `.env`
Pusimos un ejemplo de como debe estar configurado el .env real en el archivo .env.example. Este archivo incluye

| Variable | Qué es | Cómo obtenerla |
| --- | --- | --- |
| `JWT_SECRET` | Firma las sesiones de los usuarios | `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `MASTER_KEY` | Cifra las API keys de los usuarios | `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` |
| `DATABASE_URL` | Base de datos | Déjala como viene para usar el Postgres local de Docker, o pon la cadena de conexión de tu base en [Neon](https://neon.tech) |

### 4. Levantar la app
```bash
docker compose up --build
```
La primera vez tarda unos minutos. Después:
- Juego: http://localhost:5173
- API: http://localhost:8000

Para detenerla: `Ctrl + C`, o `docker compose down`.

### 5. Crear tu cuenta
Entra a http://localhost:5173 y regístrate. Cada base de datos empieza vacía: las cuentas creadas en otra
base (por ejemplo, la de otra persona) no aparecen en la tuya.

### Usar la misma cuenta en varias computadoras
Las cuentas viven en la base de datos, no en el código. Para entrar con el mismo usuario desde otra
computadora, usa una base en la nube (por ejemplo Neon) y copia a su `.env` los **mismos** valores de:
- `DATABASE_URL`: así ves los mismos usuarios y cursos.
- `MASTER_KEY`: si cambia, las API keys guardadas no se pueden descifrar.
- `JWT_SECRET`: si cambia, las sesiones de una computadora no sirven en la otra.

Para comprobar a qué base estás conectado (oculta la contraseña):
```bash
grep '^DATABASE_URL' .env | sed -E 's#://[^@]*@#://***@#'
```

### Para desarrollar (opcional)
Requiere Python 3.12 con [uv](https://docs.astral.sh/uv/) y Node 22:
```bash
cd backend && uv venv --python 3.12 .venv && uv pip install --python .venv -e ".[dev]" && cd ..
cd frontend && npm ci && cd ..
make verify   # corre todas las pruebas y el lint
```

### Demo en GitHub Pages
GitHub Pages solo sirve archivos estáticos, así que ahí se publica una **demo**: el frontend con la
API simulada (`VITE_MOCK=1`). Corre en el navegador, no guarda progreso real y no importa ni genera
cursos. El juego completo necesita el backend (`docker compose up --build`).

- Se publica sola con `.github/workflows/pages.yml` en cada push a `main` (o a mano desde *Actions*).
  Hay que activarla una vez en *Settings → Pages → Source: GitHub Actions*.
- Dirección: `https://<organización>.github.io/<repo>/`.
- Cuenta de la demo: `demo@pixtart.mx` / `contrasena123`.
- Probarla en local con la misma base que Pages:
  ```bash
  cd frontend && PIXTART_BASE=/Pixtart/ npm run build:demo
  ```
