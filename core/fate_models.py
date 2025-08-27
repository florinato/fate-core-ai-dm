"""
Modelos de datos para FATE Core basados en el manual oficial.
Generado automáticamente desde manual_rol_FATE.pdf

📊 Análisis del manual:
- Secciones encontradas: 158
- Términos clave: habilidad, estrés, consecuencia, aspecto, punto_destino, invocación, compulsión, dados_fate, escalera
- Acciones identificadas: superar, atacar, defender, defend
- Escalera de dificultad: terrible, bueno, malo, mediocre, legendario, épico
- Habilidades encontradas: las, fichas, dados, dados, emos
- Elementos de personaje: problema, concepto principal, casillas de estrés, pirámide de habilidades
"""

import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional


class FATEAction(Enum):
    """Las cuatro acciones básicas de FATE encontradas en el manual."""

    SUPERAR = "superar"
    CREAR_VENTAJA = "crear_ventaja"
    ATACAR = "atacar"
    DEFENDER = "defender"


class DificultadFATE(Enum):
    """Escalera de dificultades de FATE."""

    TERRIBLE = -2
    MALO = -1
    MEDIOCRE = 0
    REGULAR = 1
    BUENO = 2
    GENIAL = 3
    FANTASTICO = 4
    EPICO = 5
    LEGENDARIO = 6


@dataclass
class Aspecto:
    """Representa un aspecto en FATE."""

    nombre: str
    tipo: str  # "concepto_principal", "problema", "situacional", etc.
    invocaciones_gratuitas: int = 0
    descripcion: Optional[str] = None


@dataclass
class Habilidad:
    """Representa una habilidad en FATE."""

    nombre: str
    nivel: int
    descripcion: Optional[str] = None


@dataclass
class Consecuencia:
    """Representa una consecuencia en FATE."""

    severidad: str  # "leve", "moderada", "severa"
    descripcion: str
    aspecto_asociado: Optional[str] = None


@dataclass
class PersonajeFATE:
    """Modelo completo de personaje FATE basado en el manual."""

    # Aspectos del personaje
    concepto_principal: str
    problema: str
    aspectos_adicionales: List[str]

    # Habilidades (pirámide)
    habilidades: Dict[str, int]

    # Estrés y consecuencias
    estres_fisico: List[bool]  # Casillas de estrés
    estres_mental: List[bool]
    consecuencias: List[Consecuencia]

    # Recursos
    puntos_destino: int
    recarga: int  # Puntos de destino de recarga

    # Metadatos
    nombre: str
    descripcion: Optional[str] = None


@dataclass
class ResultadoFATE:
    """Resultado de una acción en FATE."""

    exito: bool
    grado_exito: int  # Diferencia entre tirada y dificultad
    aspectos_creados: List[Aspecto]
    consecuencias: List[str]
    narracion: str
    puntos_destino_gastados: int = 0


@dataclass
class EscenaFATE:
    """Escena con aspectos situacionales de FATE."""

    nombre: str
    descripcion: str
    aspectos_situacionales: List[Aspecto]
    personajes_presentes: List[PersonajeFATE]
    dificultad_base: int = 0


class MotorFATE:
    """Motor de reglas FATE basado en el manual oficial."""

    def __init__(self):
        self.dados_fate = [-1, -1, 0, 0, 1, 1]  # Simulación de 4dF

    def tirar_dados(self) -> int:
        """Simula una tirada de 4dF."""
        

        return sum(random.choice(self.dados_fate) for _ in range(4))

    def resolver_accion(
        self,
        personaje: PersonajeFATE,
        accion: FATEAction,
        habilidad: str,
        dificultad: int,
        aspectos_invocados: List[str] = None,
    ) -> ResultadoFATE:
        """Resuelve una acción usando las reglas de FATE."""

        # Tirada base
        tirada = self.tirar_dados()
        nivel_habilidad = personaje.habilidades.get(habilidad, 0)

        # Bonificaciones por aspectos
        bonus_aspectos = len(aspectos_invocados or []) * 2

        # Total
        total = tirada + nivel_habilidad + bonus_aspectos
        grado_exito = total - dificultad

        # Generar narración específica por tipo de acción
        accion_texto = {
            FATEAction.SUPERAR: "superar obstáculo",
            FATEAction.CREAR_VENTAJA: "crear ventaja",
            FATEAction.ATACAR: "atacar",
            FATEAction.DEFENDER: "defender",
        }.get(accion, "realizar acción")

        return ResultadoFATE(
            exito=grado_exito >= 0,
            grado_exito=grado_exito,
            aspectos_creados=[],
            consecuencias=[],
            narracion=f"Intento de {accion_texto}: {tirada} + {nivel_habilidad} + {bonus_aspectos} = {total} vs {dificultad}",
            puntos_destino_gastados=len(aspectos_invocados or []),
        )
