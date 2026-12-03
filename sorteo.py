"""Sorteos de la Lotería Nacional de Beneficencia de Panamá.

Un sorteo reúne un primer, un segundo y un tercer premio. Los tres tienen
número ganador y lugar de emisión. Solo el primer premio tiene letras, serie
y folio, en ese orden.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum


def _sin_acentos(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(caracter for caracter in descompuesto if not unicodedata.combining(caracter))


def _clave(texto: str) -> str:
    return " ".join(_sin_acentos(texto).lower().split())


class TipoSorteo(Enum):
    MIERCOLITO = "Miercolito"
    DOMINICAL = "Dominical"
    GORDITO_DEL_ZODIACO = "Gordito del Zodiaco"
    EXTRAORDINARIO = "Extraordinario"

    @classmethod
    def desde(cls, valor: TipoSorteo | str) -> TipoSorteo:
        if isinstance(valor, cls):
            return valor
        clave = _clave(str(valor))
        alias = {
            "miercolito": cls.MIERCOLITO,
            "dominical": cls.DOMINICAL,
            "gordito del zodiaco": cls.GORDITO_DEL_ZODIACO,
            "gordito": cls.GORDITO_DEL_ZODIACO,
            "extraordinario": cls.EXTRAORDINARIO,
        }
        if clave not in alias:
            nombres = ", ".join(tipo.value for tipo in cls)
            raise ValueError(f"Tipo de sorteo desconocido: {valor}. Los tipos son: {nombres}.")
        return alias[clave]


class LugarEmision(Enum):
    BOCAS_DEL_TORO = "Bocas del Toro"
    COCLE = "Coclé"
    COLON = "Colón"
    CHIRIQUI = "Chiriquí"
    DARIEN = "Darién"
    HERRERA = "Herrera"
    LOS_SANTOS = "Los Santos"
    PANAMA = "Panamá"
    PANAMA_OESTE = "Panamá Oeste"
    VERAGUAS = "Veraguas"

    def __str__(self) -> str:
        return self.value

    @classmethod
    def desde(cls, valor: LugarEmision | str) -> LugarEmision:
        if isinstance(valor, cls):
            return valor
        clave = _clave(str(valor))
        for lugar in cls:
            if _clave(lugar.value) == clave:
                return lugar
        raise ValueError(f"Lugar de emisión desconocido: {valor}.")


@dataclass(frozen=True)
class ReglasSorteo:
    digitos: tuple[int, int, int]
    serie_min: int
    serie_max: int
    folio_min: int
    folio_max: int


# Topes de cada tipo. La serie y el folio aplican solo al primer premio.
# El Miercolito usa serie del 1 al 19 y folio del 1 al 21. El Gordito acorta
# el segundo y el tercer premio a dos cifras.
REGLAS: dict[TipoSorteo, ReglasSorteo] = {
    TipoSorteo.MIERCOLITO: ReglasSorteo((4, 4, 4), 1, 19, 1, 21),
    TipoSorteo.DOMINICAL: ReglasSorteo((4, 4, 4), 1, 27, 1, 15),
    TipoSorteo.GORDITO_DEL_ZODIACO: ReglasSorteo((4, 2, 2), 1, 9, 1, 25),
    TipoSorteo.EXTRAORDINARIO: ReglasSorteo((5, 5, 5), 1, 3, 1, 15),
}

LETRAS_VALIDAS = frozenset("ABCD")


@dataclass(frozen=True)
class Letras:
    """Cuatro letras del primer premio. Cada una va de la A a la D."""

    cifras: str

    def __post_init__(self) -> None:
        cifras = str(self.cifras).strip().upper()
        if len(cifras) != 4 or any(letra not in LETRAS_VALIDAS for letra in cifras):
            raise ValueError("Las letras del primer premio deben ser 4 cifras de la A a la D.")
        object.__setattr__(self, "cifras", cifras)

    def __str__(self) -> str:
        return self.cifras


def _normalizar_lugares(lugares: LugarEmision | str | tuple | list) -> tuple[LugarEmision, ...]:
    if isinstance(lugares, (str, LugarEmision)) or not isinstance(lugares, (tuple, list)):
        lugares = (lugares,)
    normalizados = tuple(LugarEmision.desde(lugar) for lugar in lugares)
    if not normalizados:
        raise ValueError("Cada número premiado necesita al menos un lugar de emisión.")
    if len(set(normalizados)) != len(normalizados):
        raise ValueError("Un número premiado no puede repetir el lugar de emisión.")
    return normalizados


def _normalizar_numero(numero: int | str, digitos: int, nombre: str) -> str:
    minimo = "0" * digitos
    maximo = "9" * digitos
    if isinstance(numero, bool) or not isinstance(numero, (int, str)):
        raise ValueError(f"El {nombre} debe ser un número de {digitos} cifras, de {minimo} a {maximo}.")
    if isinstance(numero, int):
        if not 0 <= numero < 10**digitos:
            raise ValueError(f"El {nombre} debe estar entre {minimo} y {maximo}.")
        return f"{numero:0{digitos}d}"
    texto = numero.strip()
    if not texto.isdigit() or len(texto) > digitos or int(texto) >= 10**digitos:
        raise ValueError(f"El {nombre} debe tener {digitos} cifras, de {minimo} a {maximo}.")
    return texto.zfill(digitos)


def _entero_en_rango(valor: int, minimo: int, maximo: int, nombre: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{nombre} debe ser un número entero.")
    if not minimo <= valor <= maximo:
        raise ValueError(f"{nombre} debe estar entre {minimo} y {maximo}.")


def _normalizar_fecha(valor: date | datetime | str) -> date:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return datetime.strptime(str(valor).strip(), "%d/%m/%Y").date()
    except ValueError as error:
        raise ValueError("La fecha debe tener el formato dd/mm/yyyy.") from error


def _normalizar_numero_de_sorteo(valor: int | str) -> int:
    if isinstance(valor, bool) or isinstance(valor, float):
        raise ValueError("El número de sorteo debe ser un entero mayor que cero.")
    if isinstance(valor, str):
        texto = valor.strip()
        if not texto.isdigit():
            raise ValueError("El número de sorteo debe ser un entero mayor que cero.")
        valor = int(texto)
    if not isinstance(valor, int) or valor < 1:
        raise ValueError("El número de sorteo debe ser un entero mayor que cero.")
    return valor


_SORTEOS_POR_FECHA: dict[date, Sorteo] = {}
_SORTEOS_POR_TIPO_Y_NUMERO: dict[tuple[TipoSorteo, int], Sorteo] = {}


def _asignar_numero_y_lugares(premio: PrimerPremio | SegundoPremio | TercerPremio) -> None:
    object.__setattr__(premio, "lugares", _normalizar_lugares(premio.lugares))
    if isinstance(premio.numero, int) and not isinstance(premio.numero, bool):
        if premio.numero < 0:
            raise ValueError("El número ganador no puede ser negativo.")
        object.__setattr__(premio, "numero", str(premio.numero))
        return
    texto = str(premio.numero).strip()
    if not texto.isdigit():
        raise ValueError("El número ganador solo puede contener cifras.")
    object.__setattr__(premio, "numero", texto)


def _texto_lugares(lugares: tuple[LugarEmision, ...]) -> str:
    return ", ".join(str(lugar) for lugar in lugares)


@dataclass(frozen=True)
class SegundoPremio:
    """Número ganador y lugar de emisión del segundo premio."""

    numero: str
    lugares: tuple[LugarEmision, ...]

    def __post_init__(self) -> None:
        _asignar_numero_y_lugares(self)

    def __str__(self) -> str:
        return f"{self.numero} | {_texto_lugares(self.lugares)}"


@dataclass(frozen=True)
class TercerPremio:
    """Número ganador y lugar de emisión del tercer premio."""

    numero: str
    lugares: tuple[LugarEmision, ...]

    def __post_init__(self) -> None:
        _asignar_numero_y_lugares(self)

    def __str__(self) -> str:
        return f"{self.numero} | {_texto_lugares(self.lugares)}"


@dataclass(frozen=True)
class PrimerPremio:
    """Primer premio: número, lugar de emisión, letras, serie y folio."""

    numero: str
    lugares: tuple[LugarEmision, ...]
    letras: Letras | str
    serie: int
    folio: int

    def __post_init__(self) -> None:
        _asignar_numero_y_lugares(self)
        if not isinstance(self.letras, Letras):
            object.__setattr__(self, "letras", Letras(self.letras))
        if isinstance(self.serie, bool) or not isinstance(self.serie, int):
            raise ValueError("La serie debe ser un número entero.")
        if isinstance(self.folio, bool) or not isinstance(self.folio, int):
            raise ValueError("El folio debe ser un número entero.")
        if self.serie < 1 or self.folio < 1:
            raise ValueError("La serie y el folio empiezan en 1.")

    def __str__(self) -> str:
        return (
            f"{self.numero} | {_texto_lugares(self.lugares)} | "
            f"Letras {self.letras} | Serie {self.serie} | Folio {self.folio}"
        )


@dataclass(frozen=True)
class Sorteo:
    """Conjunto de tres números premiados.

    El orden de identidad es tipo, número de sorteo y fecha. La fecha
    identifica un solo sorteo, y ese sorteo tiene una sola fecha.
    """

    tipo: TipoSorteo | str
    numero_de_sorteo: int | str
    fecha: date | datetime | str
    primer_premio: PrimerPremio
    segundo_premio: SegundoPremio
    tercer_premio: TercerPremio

    def __post_init__(self) -> None:
        tipo = TipoSorteo.desde(self.tipo)
        numero_de_sorteo = _normalizar_numero_de_sorteo(self.numero_de_sorteo)
        fecha = _normalizar_fecha(self.fecha)
        reglas = REGLAS[tipo]
        primer_premio = self._ajustar_primer(self.primer_premio, reglas)
        segundo_premio = self._ajustar_premio(self.segundo_premio, SegundoPremio, reglas.digitos[1], "segundo premio")
        tercer_premio = self._ajustar_premio(self.tercer_premio, TercerPremio, reglas.digitos[2], "tercer premio")
        clave = (tipo, numero_de_sorteo)
        if fecha in _SORTEOS_POR_FECHA:
            raise ValueError("Ya existe un sorteo en esa fecha.")
        if clave in _SORTEOS_POR_TIPO_Y_NUMERO:
            raise ValueError("Ya existe un sorteo con ese tipo y número.")
        self._validar_orden_de_fecha(tipo, numero_de_sorteo, fecha)
        object.__setattr__(self, "tipo", tipo)
        object.__setattr__(self, "numero_de_sorteo", numero_de_sorteo)
        object.__setattr__(self, "fecha", fecha)
        object.__setattr__(self, "primer_premio", primer_premio)
        object.__setattr__(self, "segundo_premio", segundo_premio)
        object.__setattr__(self, "tercer_premio", tercer_premio)
        _SORTEOS_POR_FECHA[fecha] = self
        _SORTEOS_POR_TIPO_Y_NUMERO[clave] = self

    @property
    def reglas(self) -> ReglasSorteo:
        return REGLAS[self.tipo]

    @classmethod
    def por_tipo_y_numero(cls, tipo: TipoSorteo | str, numero_de_sorteo: int | str) -> Sorteo:
        clave = (TipoSorteo.desde(tipo), _normalizar_numero_de_sorteo(numero_de_sorteo))
        sorteo = _SORTEOS_POR_TIPO_Y_NUMERO.get(clave)
        if sorteo is None:
            raise ValueError("No hay un sorteo con ese tipo y número.")
        return sorteo

    @classmethod
    def por_fecha(cls, fecha: date | datetime | str) -> Sorteo:
        sorteo = _SORTEOS_POR_FECHA.get(_normalizar_fecha(fecha))
        if sorteo is None:
            raise ValueError("No hay un sorteo en esa fecha.")
        return sorteo

    @staticmethod
    def _validar_orden_de_fecha(tipo: TipoSorteo, numero_de_sorteo: int, fecha: date) -> None:
        """Compara la fecha con el sorteo anterior y el siguiente más cercanos del mismo tipo."""
        anteriores = []
        siguientes = []
        for (tipo_guardado, numero_guardado), sorteo in _SORTEOS_POR_TIPO_Y_NUMERO.items():
            if tipo_guardado is not tipo:
                continue
            if numero_guardado < numero_de_sorteo:
                anteriores.append(sorteo)
            elif numero_guardado > numero_de_sorteo:
                siguientes.append(sorteo)
        if anteriores:
            anterior = max(anteriores, key=lambda sorteo: sorteo.numero_de_sorteo)
            if fecha <= anterior.fecha:
                raise ValueError(
                    "La fecha debe ser posterior a la del sorteo "
                    + str(anterior.numero_de_sorteo)
                    + " ("
                    + anterior.fecha.strftime("%d/%m/%Y")
                    + ")."
                )
        if siguientes:
            siguiente = min(siguientes, key=lambda sorteo: sorteo.numero_de_sorteo)
            if fecha >= siguiente.fecha:
                raise ValueError(
                    "La fecha debe ser anterior a la del sorteo "
                    + str(siguiente.numero_de_sorteo)
                    + " ("
                    + siguiente.fecha.strftime("%d/%m/%Y")
                    + ")."
                )

    @classmethod
    def ultimo_de_tipo(cls, tipo: TipoSorteo | str) -> Sorteo | None:
        """Sorteo más reciente de un tipo, por fecha, sin importar el orden en que se ingresó."""
        tipo = TipoSorteo.desde(tipo)
        jugados = [sorteo for (tipo_guardado, _), sorteo in _SORTEOS_POR_TIPO_Y_NUMERO.items() if tipo_guardado is tipo]
        if not jugados:
            return None
        return max(jugados, key=lambda sorteo: sorteo.fecha)

    @classmethod
    def ultimo_jugado(cls) -> Sorteo | None:
        """Sorteo más reciente de cualquier tipo, por fecha, sin importar el orden en que se ingresó."""
        if not _SORTEOS_POR_FECHA:
            return None
        return max(_SORTEOS_POR_FECHA.values(), key=lambda sorteo: sorteo.fecha)

    def eliminar(self) -> None:
        _SORTEOS_POR_FECHA.pop(self.fecha, None)
        _SORTEOS_POR_TIPO_Y_NUMERO.pop((self.tipo, self.numero_de_sorteo), None)

    def caracteristicas(self) -> tuple[tuple[str, str], ...]:
        """Mismo orden para las dos búsquedas: tipo, número, fecha y premios."""
        primer = self.primer_premio
        segundo = self.segundo_premio
        tercero = self.tercer_premio
        return (
            ("Tipo de sorteo", self.tipo.value),
            ("Numero de sorteo", str(self.numero_de_sorteo)),
            ("Fecha", self.fecha.strftime("%d/%m/%Y")),
            ("Primer premio", primer.numero),
            ("Lugares de emision del primer premio", _texto_lugares(primer.lugares)),
            ("Letras", str(primer.letras)),
            ("Serie", str(primer.serie)),
            ("Folio", str(primer.folio)),
            ("Segundo premio", segundo.numero),
            ("Lugares de emision del segundo premio", _texto_lugares(segundo.lugares)),
            ("Tercer premio", tercero.numero),
            ("Lugares de emision del tercer premio", _texto_lugares(tercero.lugares)),
        )

    def __str__(self) -> str:
        return "\n".join(f"{nombre}: {valor}" for nombre, valor in self.caracteristicas())

    @staticmethod
    def _ajustar_primer(premio: PrimerPremio, reglas: ReglasSorteo) -> PrimerPremio:
        if type(premio) is not PrimerPremio:
            raise TypeError("El primer premio debe ser un PrimerPremio.")
        _entero_en_rango(premio.serie, reglas.serie_min, reglas.serie_max, "La serie del primer premio")
        _entero_en_rango(premio.folio, reglas.folio_min, reglas.folio_max, "El folio del primer premio")
        return PrimerPremio(
            _normalizar_numero(premio.numero, reglas.digitos[0], "primer premio"),
            premio.lugares,
            premio.letras,
            premio.serie,
            premio.folio,
        )

    @staticmethod
    def _ajustar_premio(premio: SegundoPremio | TercerPremio, clase: type, digitos: int, nombre: str) -> SegundoPremio | TercerPremio:
        if type(premio) is not clase:
            raise TypeError(f"El {nombre} debe ser un {clase.__name__}.")
        return clase(
            _normalizar_numero(premio.numero, digitos, nombre),
            premio.lugares,
        )
