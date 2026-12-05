"""Clase abstracta."""
from abc import abstractmethod

from entidades import EntidadBase
from excepciones import ServicioInvalidoError, CalculoInconsistenteError, ParametroFaltanteError

IVA = 0.19


class Servicio(EntidadBase):
    def __init__(self, nombre=None, tarifa_hora=None, disponible=True):
        super().__init__()
        if nombre is None or str(nombre).strip() == "":
            raise ParametroFaltanteError("El servicio requiere un nombre")
        if not isinstance(tarifa_hora, (int, float)) or isinstance(tarifa_hora, bool) or tarifa_hora <= 0:
            raise ServicioInvalidoError(f"Tarifa por hora inválida: {tarifa_hora!r}")
        self._nombre = str(nombre).strip()
        self._tarifa_hora = float(tarifa_hora)
        self._disponible = bool(disponible)

    @property
    def nombre(self):
        return self._nombre

    @property
    def tarifa_hora(self):
        return self._tarifa_hora

    @property
    def disponible(self):
        return self._disponible

    @disponible.setter
    def disponible(self, valor):
        self._disponible = bool(valor)

    @abstractmethod
    def validar_parametros(self, horas) -> None:
        """Valida la duración solicitada según las reglas del servicio."""

    @abstractmethod
    def costo_base(self, horas) -> float:
        """Costo sin impuestos ni descuentos."""

    def calcular_costo(self, horas, impuesto=None, descuento=0.0) -> float:
        """Cálculo de costo con parámetros opcionales (sobrecarga simulada en Python).

        calcular_costo(h)                  -> costo base
        calcular_costo(h, impuesto=0.19)   -> costo + impuesto
        calcular_costo(h, descuento=0.10)  -> costo con descuento
        calcular_costo(h, 0.19, 0.10)      -> descuento y luego impuesto
        """
        self.validar_parametros(horas)
        if not 0 <= descuento < 1:
            raise CalculoInconsistenteError(f"Descuento fuera de rango: {descuento}")
        if impuesto is not None and not 0 <= impuesto <= 1:
            raise CalculoInconsistenteError(f"Impuesto fuera de rango: {impuesto}")
        total = self.costo_base(horas) * (1 - descuento)
        if impuesto:
            total *= 1 + impuesto
        if total < 0:
            raise CalculoInconsistenteError("El costo calculado es negativo")
        return round(total, 2)

    def describir(self) -> str:
        estado = "disponible" if self._disponible else "NO disponible"
        return f"{self.__class__.__name__} '{self._nombre}' - ${self._tarifa_hora:,.0f}/h ({estado})"


class ReservaSala(Servicio):
    def __init__(self, nombre=None, tarifa_hora=None, capacidad=None, disponible=True):
        super().__init__(nombre, tarifa_hora, disponible)
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise ServicioInvalidoError(f"Capacidad inválida: {capacidad!r}")
        self._capacidad = capacidad

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 1 <= horas <= 8:
            raise ServicioInvalidoError(f"Una sala se reserva de 1 a 8 horas (recibido: {horas!r})")

    def costo_base(self, horas):
        return self._tarifa_hora * horas

    def describir(self):
        return super().describir() + f" | capacidad {self._capacidad} personas"


class AlquilerEquipo(Servicio):
    RECARGO_SEGURO = 0.05

    def __init__(self, nombre=None, tarifa_hora=None, tipo_equipo=None, disponible=True):
        super().__init__(nombre, tarifa_hora, disponible)
        if not tipo_equipo:
            raise ParametroFaltanteError("Debe indicar el tipo de equipo")
        self._tipo_equipo = tipo_equipo

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 1 <= horas <= 72:
            raise ServicioInvalidoError(f"Un equipo se alquila de 1 a 72 horas (recibido: {horas!r})")

    def costo_base(self, horas):
        return self._tarifa_hora * horas * (1 + self.RECARGO_SEGURO)

    def describir(self):
        return super().describir() + f" | equipo: {self._tipo_equipo}"


class Asesoria(Servicio):
    def __init__(self, nombre=None, tarifa_hora=None, especialidad=None, disponible=True):
        super().__init__(nombre, tarifa_hora, disponible)
        if not especialidad:
            raise ParametroFaltanteError("Debe indicar la especialidad")
        self._especialidad = especialidad

    def validar_parametros(self, horas):
        if not isinstance(horas, (int, float)) or not 0.5 <= horas <= 4:
            raise ServicioInvalidoError(f"Una asesoría dura de 0.5 a 4 horas (recibido: {horas!r})")

    def costo_base(self, horas):
        base = self._tarifa_hora * horas
        return base * 0.9 if horas > 2 else base

    def describir(self):
        return super().describir() + f" | especialidad: {self._especialidad}"
