"""Clase Cliente con validaciones robustas y datos personales."""
import re

from entidades import EntidadBase
from excepciones import DatoInvalidoError, ParametroFaltanteError, ClienteInvalidoError

_PATRON_EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


class Cliente(EntidadBase):
    def __init__(self, nombre=None, documento=None, email=None, telefono=None):
        super().__init__()
        try:
            self.__nombre = self._validar_nombre(nombre)
            self.__documento = self._validar_documento(documento)
            self.__email = self._validar_email(email)
            self.__telefono = self._validar_telefono(telefono)
        except (DatoInvalidoError, ParametroFaltanteError) as e:
            raise ClienteInvalidoError(f"No se pudo crear el cliente: {e}") from e

    # validaciones 
    @staticmethod
    def _validar_nombre(nombre):
        if nombre is None or str(nombre).strip() == "":
            raise ParametroFaltanteError("El nombre es obligatorio")
        if not isinstance(nombre, str) or len(nombre.strip()) < 3 or any(c.isdigit() for c in nombre):
            raise DatoInvalidoError(f"Nombre inválido: {nombre!r}")
        return nombre.strip().title()

    @staticmethod
    def _validar_documento(documento):
        if documento is None or str(documento).strip() == "":
            raise ParametroFaltanteError("El documento es obligatorio")
        doc = str(documento).strip()
        if not doc.isdigit() or not (6 <= len(doc) <= 12):
            raise DatoInvalidoError(f"Documento inválido: {documento!r} (6 a 12 dígitos)")
        return doc

    @staticmethod
    def _validar_email(email):
        if email is None or str(email).strip() == "":
            raise ParametroFaltanteError("El correo es obligatorio")
        if not _PATRON_EMAIL.match(str(email).strip()):
            raise DatoInvalidoError(f"Correo inválido: {email!r}")
        return str(email).strip().lower()

    @staticmethod
    def _validar_telefono(telefono):
        if telefono is None or str(telefono).strip() == "":
            raise ParametroFaltanteError("El teléfono es obligatorio")
        tel = str(telefono).strip()
        if not tel.isdigit() or len(tel) != 10:
            raise DatoInvalidoError(f"Teléfono inválido: {telefono!r} (10 dígitos)")
        return tel

    # acceso encapsulado 
    @property
    def nombre(self):
        return self.__nombre

    @property
    def documento(self):
        return self.__documento

    @property
    def email(self):
        return self.__email

    @property
    def telefono(self):
        return self.__telefono

    @email.setter
    def email(self, valor):
        self.__email = self._validar_email(valor)

    def describir(self) -> str:
        return f"Cliente #{self.id}: {self.nombre} (doc. {self.documento}, {self.email})"
