"""Excepciones personalizadas del sistema Software FJ."""


class ErrorSoftwareFJ(Exception):
    """Excepción base de todo el sistema."""


class DatoInvalidoError(ErrorSoftwareFJ):
    """Un dato recibido no cumple las validaciones."""


class ParametroFaltanteError(ErrorSoftwareFJ):
    """Falta un parámetro obligatorio."""


class ClienteInvalidoError(ErrorSoftwareFJ):
    """El cliente no puede crearse o no existe."""


class ServicioNoDisponibleError(ErrorSoftwareFJ):
    """El servicio solicitado no está disponible."""


class ServicioInvalidoError(ErrorSoftwareFJ):
    """Los parámetros del servicio son inválidos."""


class OperacionNoPermitidaError(ErrorSoftwareFJ):
    """La operación no es válida para el estado actual."""


class ReservaError(ErrorSoftwareFJ):
    """Error general al crear o procesar una reserva."""


class CalculoInconsistenteError(ErrorSoftwareFJ):
    """El cálculo de costos produjo un resultado inconsistente."""
