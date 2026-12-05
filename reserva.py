"""Clase Reserva."""
from cliente import Cliente
from entidades import EntidadBase
from excepciones import (OperacionNoPermitidaError, ReservaError, ServicioNoDisponibleError,
                         ErrorSoftwareFJ, ServicioInvalidoError)
from logger import log
from servicios import Servicio, IVA

PENDIENTE, CONFIRMADA, CANCELADA, PROCESADA = "PENDIENTE", "CONFIRMADA", "CANCELADA", "PROCESADA"


class Reserva(EntidadBase):
    def __init__(self, cliente, servicio, horas):
        super().__init__()
        if not isinstance(cliente, Cliente):
            raise ReservaError("La reserva requiere un cliente válido")
        if not isinstance(servicio, Servicio):
            raise ReservaError("La reserva requiere un servicio válido")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre}' no está disponible")
        try:
            servicio.validar_parametros(horas)
        except ServicioInvalidoError as e:
            raise ReservaError(f"Duración inválida para la reserva: {e}") from e
        self._cliente, self._servicio, self._horas = cliente, servicio, horas
        self._estado = PENDIENTE
        self._costo_final = None

    @property
    def estado(self):
        return self._estado

    @property
    def cliente(self):
        return self._cliente

    @property
    def servicio(self):
        return self._servicio

    @property
    def horas(self):
        return self._horas

    @property
    def costo_final(self):
        return self._costo_final

    def confirmar(self):
        if self._estado != PENDIENTE:
            raise OperacionNoPermitidaError(
                f"No se puede confirmar una reserva en estado {self._estado}")
        self._estado = CONFIRMADA
        log.info("Reserva #%s confirmada", self.id)

    def cancelar(self):
        if self._estado in (CANCELADA, PROCESADA):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar una reserva en estado {self._estado}")
        self._estado = CANCELADA
        log.info("Reserva #%s cancelada", self.id)

    def procesar(self, descuento=0.0):
        """Procesa la reserva calculando el costo (try/except/else/finally)."""
        try:
            if self._estado != CONFIRMADA:
                raise OperacionNoPermitidaError(
                    f"Solo se procesan reservas CONFIRMADAS (actual: {self._estado})")
            costo = self._servicio.calcular_costo(self._horas, IVA, descuento)
        except ErrorSoftwareFJ as e:
            log.error("Fallo al procesar reserva #%s: %s", self.id, e)
            raise ReservaError(f"No se pudo procesar la reserva #{self.id}") from e
        else:
            self._costo_final = costo
            self._estado = PROCESADA
            log.info("Reserva #%s procesada. Total con IVA: $%s", self.id, f"{costo:,.2f}")
            return costo
        finally:
            log.info("Intento de procesamiento de reserva #%s finalizado (estado=%s)",
                     self.id, self._estado)

    def describir(self):
        return (f"Reserva #{self.id} [{self._estado}] {self._cliente.nombre} -> "
                f"{self._servicio.nombre} ({self._horas} h)")
