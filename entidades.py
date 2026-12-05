"""Clase abstracta."""
from abc import ABC, abstractmethod
from itertools import count


class EntidadBase(ABC):
    """Toda entidad tiene un id único y debe poder describirse."""

    _contador = count(1)

    def __init__(self):
        self._id = next(EntidadBase._contador)

    @property
    def id(self) -> int:
        return self._id

    @abstractmethod
    def describir(self) -> str:
        """Devuelve una descripción legible de la entidad."""

    def __str__(self) -> str:
        return self.describir()
