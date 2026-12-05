"""Gestor central."""
from cliente import Cliente
from excepciones import ErrorSoftwareFJ, ClienteInvalidoError
from logger import log
from reserva import Reserva


class GestorFJ:
    def __init__(self):
        self.clientes: list[Cliente] = []
        self.servicios: list = []
        self.reservas: list[Reserva] = []
        self.ultimo_error = None  # detalle del último error (lo usa la interfaz gráfica)

    def _ejecutar(self, descripcion, funcion, *args, **kwargs):
        """Ejecuta una operación; si falla registra el error y el sistema sigue activo."""
        self.ultimo_error = None
        try:
            resultado = funcion(*args, **kwargs)
        except ErrorSoftwareFJ as e:
            causa = f" | causa: {e.__cause__!r}" if e.__cause__ else ""
            log.error("%s -> %s: %s%s", descripcion, type(e).__name__, e, causa)
            print(f"  [ERROR CONTROLADO] {descripcion}: {e}")
            if e.__cause__ and str(e.__cause__) not in str(e):
                self.ultimo_error = f"{e} ({e.__cause__})"
            else:
                self.ultimo_error = str(e)
            return None
        except Exception as e:  # error inesperado: tampoco detiene la aplicación
            log.critical("%s -> error inesperado %s: %s", descripcion, type(e).__name__, e)
            print(f"  [ERROR INESPERADO] {descripcion}: {e}")
            self.ultimo_error = f"Unexpected error: {e}"
            return None
        else:
            log.info("%s -> OK", descripcion)
            print(f"  [OK] {descripcion}")
            return resultado

    def registrar_cliente(self, **datos):
        cliente = self._ejecutar("Registrar cliente", Cliente, **datos)
        if cliente:
            self.clientes.append(cliente)
        return cliente

    def registrar_servicio(self, clase, **datos):
        servicio = self._ejecutar(f"Crear servicio {clase.__name__}", clase, **datos)
        if servicio:
            self.servicios.append(servicio)
        return servicio

    def crear_reserva(self, cliente, servicio, horas):
        def _crear():
            if cliente is None or cliente not in self.clientes:
                raise ClienteInvalidoError("El cliente no está registrado en el sistema")
            return Reserva(cliente, servicio, horas)
        reserva = self._ejecutar("Crear reserva", _crear)
        if reserva:
            self.reservas.append(reserva)
        return reserva

    def operar_reserva(self, reserva, accion, **kwargs):
        if reserva is None:
            print(f"  [ERROR CONTROLADO] {accion}: no hay reserva sobre la cual operar")
            log.error("%s -> reserva inexistente", accion)
            self.ultimo_error = "No reservation to operate on"
            return None
        return self._ejecutar(f"{accion} reserva #{reserva.id}", getattr(reserva, accion), **kwargs)

    def cotizar(self, servicio, horas, impuesto=None, descuento=0.0):
        """Calcula un costo (sin crear reserva) con el mismo manejo de errores."""
        return self._ejecutar(f"Cotizar {servicio.nombre}", servicio.calcular_costo,
                              horas, impuesto, descuento)
