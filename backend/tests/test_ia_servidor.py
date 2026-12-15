"""D-2026-12-14-01: Pixtart no requiere API keys ni paga inferencia. Con `IA_SERVIDOR` apagado
(el valor por defecto) ninguna ruta usa una key guardada, no se aceptan keys nuevas y las keys
existentes se conservan (no se borran datos). Ver harness/core/funciones.json, F-012.
"""

import re
from pathlib import Path

import pytest

from app.core.config import Settings, get_settings
from app.keys import service
from app.main import app
from app.models.usuarios import Usuario
from app.keys.validador import obtener_validador

KEY = "sk-ant-api03-secreto-de-prueba-WXYZ"
APP = Path(__file__).resolve().parents[1] / "app"


class _Validador:
    def validar(self, proveedor, api_key, modelo):
        return None


def test_por_defecto_la_ia_del_servidor_esta_apagada(monkeypatch):
    monkeypatch.delenv("IA_SERVIDOR", raising=False)
    assert Settings(_env_file=None).ia_servidor is False


def _con_key(db):
    u = Usuario(correo="k@x.com", hash_contrasena="x", fecha_nacimiento=__import__("datetime").date(1990, 1, 1))
    db.add(u)
    db.commit()
    service.guardar_key(db, u.id, "anthropic", KEY, None, _Validador())
    return u


def test_apagada_ninguna_ruta_obtiene_la_key(db, monkeypatch):
    u = _con_key(db)
    monkeypatch.setattr(get_settings(), "ia_servidor", False)
    assert service.obtener_key_descifrada(db, u.id) is None
    assert service.listar_keys(db, u.id), "la key guardada se conserva: no se borran datos"
    monkeypatch.setattr(get_settings(), "ia_servidor", True)
    assert service.obtener_key_descifrada(db, u.id) == KEY


def test_apagada_no_se_aceptan_keys_nuevas(client, db, monkeypatch):
    from app.auth.deps import usuario_actual

    u = Usuario(correo="n@x.com", hash_contrasena="x", fecha_nacimiento=__import__("datetime").date(1990, 1, 1))
    db.add(u)
    db.commit()
    app.dependency_overrides[usuario_actual] = lambda: u
    app.dependency_overrides[obtener_validador] = lambda: _Validador()
    monkeypatch.setattr(get_settings(), "ia_servidor", False)
    r = client.post("/api/keys", json={"proveedor": "anthropic", "api_key": KEY})
    assert r.status_code == 403, r.text
    assert "HARNESS-CURSOS-LLM" in r.json()["detail"] or "tu LLM" in r.json()["detail"]
    assert KEY not in r.text


def test_solo_estos_modulos_crean_clientes_de_ia():
    """Toda llamada a un proveedor pasa por una key de `obtener_key_descifrada` (o por el
    validador al guardarla). Un cliente nuevo en otro módulo tiene que revisarse aquí."""
    permitidos = {
        "llm/anthropic_cliente.py", "play/pista.py", "play/revision.py", "keys/validador.py",
    }
    encontrados = {
        str(p.relative_to(APP))
        for p in APP.rglob("*.py")
        if re.search(r"\banthropic\.Anthropic\(|\bopenai\.|\bOpenAI\(", p.read_text(encoding="utf-8"))
    }
    assert encontrados <= permitidos, encontrados - permitidos


@pytest.fixture(autouse=True)
def _limpiar():
    yield
    app.dependency_overrides.clear()
