"""Modelos Pydantic de entrada de la API de cursos (ver CONTRATO.md, «Cursos desde PDF»)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TipoPregunta = Literal[
    "multiple_choice",
    "true_false",
    "fill_text",
    "fill_code",
    "numeric",
    "ordering",
    "open",
    "math_problem",
    "proof",
]


class ConfigCurso(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str | None = Field(default=None, max_length=200)
    num_preguntas: int = Field(ge=5, le=200)
    dificultad: int = Field(ge=1, le=5)
    tipos: list[TipoPregunta] = Field(min_length=1)
    instrucciones: str = Field(default="", max_length=2000)
    tiempos_por_tipo: dict[TipoPregunta, int] | None = None
    repaso: Literal["fsrs", "leitner"]
    # Nivel final de cada sección (Q35): número de preguntas N y calificación mínima g en %.
    final_n: int = Field(default=10, ge=3, le=40)
    final_g: int = Field(default=70, ge=60, le=100)

    @field_validator("tipos")
    @classmethod
    def _sin_repetidos(cls, v: list[str]) -> list[str]:
        return list(dict.fromkeys(v))

    @field_validator("tiempos_por_tipo")
    @classmethod
    def _tiempos(cls, v: dict | None) -> dict | None:
        if v is not None and any(not 5 <= s <= 3600 for s in v.values()):
            raise ValueError("cada tiempo debe estar entre 5 y 3600 segundos")
        return v


class PreguntaImportada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: TipoPregunta
    enunciado: str = Field(max_length=2000)
    respuesta: Any
    opciones: list[str] | None = Field(default=None, max_length=10)
    tolerancia: float | None = None
    explicacion: str = Field(default="", max_length=3000)
    pista: str | None = Field(default=None, max_length=1000)
    dificultad: int = Field(default=3, ge=1, le=5)
    tiempo_s: int | None = Field(default=None, ge=5, le=3600)
    fuente_pagina: int | None = None
    fuente_documento: str | None = Field(default=None, max_length=255)


def _titulo_no_vacio(valor: str) -> str:
    valor = valor.strip()
    if not valor:
        raise ValueError("el título no puede estar vacío")
    return valor


def _texto(max_len: int) -> Any:
    return Field(default="", max_length=max_len)


class ConceptoTeoria(BaseModel):
    """Un concepto de teoría (F-018). Plantilla del repositorio de estudio de SO del autor.

    Todo es texto plano: la UI lo muestra como texto, nunca como HTML."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
    titulo: str = Field(max_length=200)
    en_una_frase: str = Field(max_length=800)
    por_que: str = _texto(3000)
    analogia: str = _texto(2000)
    pasos: list[str] = Field(default_factory=list, max_length=15)
    diagrama: str = _texto(4000)
    costo: str = _texto(3000)
    trampas: list[str] = Field(default_factory=list, max_length=10)
    respuesta_modelo: str = _texto(4000)
    ponte_a_prueba: list[str] = Field(default_factory=list, max_length=10)
    importancia: int | None = Field(default=None, ge=1, le=10)
    minutos: int | None = Field(default=None, ge=1, le=600)

    @field_validator("titulo", "en_una_frase")
    @classmethod
    def _obligatorio(cls, valor: str) -> str:
        return _titulo_no_vacio(valor)

    @field_validator("pasos", "trampas", "ponte_a_prueba")
    @classmethod
    def _items(cls, v: list[str]) -> list[str]:
        if any(len(x) > 1500 for x in v):
            raise ValueError("cada elemento puede tener como máximo 1500 caracteres")
        return [x.strip() for x in v if x.strip()]


class NivelImportado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(max_length=200)
    es_calentamiento: bool = False
    # Ids de conceptos de `teoria` de su sección que se muestran antes de jugar este nivel.
    conceptos: list[str] = Field(default_factory=list, max_length=20)
    preguntas: list[PreguntaImportada] = Field(default_factory=list, max_length=200)

    @field_validator("titulo")
    @classmethod
    def _titulo(cls, valor: str) -> str:
        return _titulo_no_vacio(valor)


class SeccionImportada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(max_length=200)
    niveles: list[NivelImportado] = Field(min_length=1, max_length=30)
    teoria: list[ConceptoTeoria] = Field(default_factory=list, max_length=60)

    @field_validator("titulo")
    @classmethod
    def _titulo(cls, valor: str) -> str:
        return _titulo_no_vacio(valor)

    @model_validator(mode="after")
    def _referencias(self) -> "SeccionImportada":
        ids = [c.id for c in self.teoria]
        repetidos = sorted({i for i in ids if ids.count(i) > 1})
        if repetidos:
            raise ValueError(f"conceptos de teoría repetidos: {', '.join(repetidos)}")
        for n in self.niveles:
            faltan = [c for c in n.conceptos if c not in ids]
            if faltan:
                raise ValueError(
                    f"el nivel «{n.titulo}» cita conceptos que no están en la teoría de su sección: "
                    + ", ".join(faltan)
                )
        return self


class CursoImportado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(min_length=1, max_length=200)
    tema: str = Field(default="", max_length=200)
    secciones: list[SeccionImportada] = Field(min_length=1, max_length=30)

    @field_validator("titulo")
    @classmethod
    def _titulo(cls, valor: str) -> str:
        return _titulo_no_vacio(valor)

    @model_validator(mode="after")
    def _ids_de_teoria_unicos(self) -> "CursoImportado":
        ids = [c.id for s in self.secciones for c in s.teoria]
        repetidos = sorted({i for i in ids if ids.count(i) > 1})
        if repetidos:
            raise ValueError(f"conceptos de teoría repetidos entre secciones: {', '.join(repetidos)}")
        return self


class EdicionPregunta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: TipoPregunta | None = None
    enunciado: str | None = Field(default=None, max_length=2000)
    opciones: list[str] | None = None
    respuesta: Any = None
    tolerancia: float | None = None
    explicacion: str | None = Field(default=None, max_length=3000)
    pista: str | None = Field(default=None, max_length=1000)
    dificultad: int | None = Field(default=None, ge=1, le=5)
    tiempo_s: int | None = Field(default=None, ge=5, le=3600)
    fuente_pagina: int | None = None
    fuente_documento: str | None = Field(default=None, max_length=255)


class CuerpoRegenerar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instruccion: str | None = Field(default=None, max_length=2000)
