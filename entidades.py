# entidades.py
# aqui va la clase abstracta base y la clase Cliente
# use ABC de python para las clases abstractas

from abc import ABC, abstractmethod
import re
from logger import registrar_info, registrar_error, registrar_advertencia
from excepciones import ClienteInvalidoError, SistemaFJError


# clase abstracta base

class EntidadBase(ABC):
    """
    clase abstracta que representa cualquier entidad del sistema.
    todas las entidades deben poder describirse e identificarse
    """

    @abstractmethod
    def describir(self):
        """retorna una descripcion legible de la entidad"""
        pass

    @abstractmethod
    def obtener_id(self):
        """retorna el identificador unico de la entidad"""
        pass

    def __repr__(self):
        return self.describir()


# clase Cliente

class Cliente(EntidadBase):
    """
    representa un cliente de SoftwareFJ.
    valida cedula, nombre, email y telefono al momento de crear el objeto.
    los atributos son privados para encapsular los datos personales
    """

    def __init__(self, cedula, nombre, email, telefono):
        # primero valido todo antes de asignar
        self._cedula   = self._validar_cedula(cedula)
        self._nombre   = self._validar_nombre(nombre)
        self._email    = self._validar_email(email)
        self._telefono = self._validar_telefono(telefono)
        self._activo   = True
        registrar_info(f"Cliente registrado: {self}")

    # validaciones privadas

    def _validar_cedula(self, cedula):
        cedula = str(cedula).strip().upper()
        # acepta prefijos colombianos comunes: CC, CE, TI, PA
        for prefijo in ("CC", "CE", "TI", "PA"):
            if cedula.startswith(prefijo):
                cedula = cedula  # dejo el prefijo, es valido
                break
        # la parte numerica debe existir
        parte_num = cedula.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        if not parte_num.isdigit() or len(parte_num) < 5:
            raise ClienteInvalidoError("cedula", cedula)
        return cedula

    def _validar_nombre(self, nombre):
        nombre = str(nombre).strip()
        if len(nombre) < 3:
            raise ClienteInvalidoError("nombre", nombre)
        # no puede tener numeros en el nombre
        if any(c.isdigit() for c in nombre):
            raise ClienteInvalidoError("nombre", nombre)
        return nombre

    def _validar_email(self, email):
        email = str(email).strip().lower()
        patron = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
        if not re.match(patron, email):
            raise ClienteInvalidoError("email", email)
        return email

    def _validar_telefono(self, telefono):
        tel = str(telefono).strip().replace(" ", "").replace("-", "")
        # acepta numeros colombianos: 10 digitos o con +57
        if tel.startswith("+57"):
            tel = tel[3:]
        if not tel.isdigit() or len(tel) != 10:
            raise ClienteInvalidoError("telefono", telefono)
        return tel

    # getters (propiedades)
    @property
    def cedula(self):
        return self._cedula

    @property
    def nombre(self):
        return self._nombre

    @property
    def email(self):
        return self._email

    @property
    def telefono(self):
        return self._telefono

    @property
    def activo(self):
        return self._activo

    # metodos abstractos implementados
    def describir(self):
        estado = "activo" if self._activo else "inactivo"
        return (f"Cliente [{self._cedula}] | {self._nombre} | "
                f"{self._email} | Tel: {self._telefono} | {estado}")

    def obtener_id(self):
        return self._cedula

    def desactivar(self):
        if not self._activo:
            registrar_advertencia(f"El cliente {self._cedula} ya estaba inactivo")
            return
        self._activo = False
        registrar_info(f"Cliente desactivado: {self._cedula}")

    def __str__(self):
        return self.describir()


# repositorio de clientes

class RepositorioClientes:
    """
    guarda y gestiona todos los clientes en memoria (lista interna).
    no usa base de datos, todo queda en un diccionario mientras corre el programa
    """

    def __init__(self):
        self._clientes = {}  # cedula -> objeto Cliente

    def agregar(self, cliente):
        if not isinstance(cliente, Cliente):
            raise SistemaFJError("Solo se pueden agregar objetos de tipo Cliente")
        if cliente.cedula in self._clientes:
            raise SistemaFJError(f"Ya existe un cliente con cedula {cliente.cedula}")
        self._clientes[cliente.cedula] = cliente

    def buscar(self, cedula):
        cedula = str(cedula).strip()
        if cedula not in self._clientes:
            raise SistemaFJError(f"No se encontro cliente con cedula {cedula}")
        return self._clientes[cedula]

    def listar_todos(self):
        return list(self._clientes.values())

    def total(self):
        return len(self._clientes)
