# servicios.py
# clase abstracta Servicio y las tres especializaciones:
#   - ReservaSala
#   - AlquilerEquipo
#   - AsesoriaTecnica

from abc import ABC, abstractmethod
from excepciones import (ServicioNoDisponibleError, ParametroFaltanteError,
                         CalculoInconsistenteError, SistemaFJError)
from logger import registrar_info, registrar_advertencia

IVA = 0.19  # iva colombia 2024


# clase abstracta Servicio

class Servicio(ABC):
    """
    clase base abstracta para todos los servicios de SoftwareFJ.
    cada servicio tiene codigo, nombre, precio base y disponibilidad
    """

    def __init__(self, codigo, nombre, precio_hora):
        if not codigo or not nombre:
            raise ParametroFaltanteError("codigo o nombre")
        if precio_hora <= 0:
            raise SistemaFJError("El precio por hora debe ser mayor a 0")
        self._codigo      = codigo
        self._nombre      = nombre
        self._precio_hora = precio_hora
        self._disponible  = True

    #  metodos abstractos

    @abstractmethod
    def describir(self):
        pass

    @abstractmethod
    def validar_parametros(self, horas, **kwargs):
        """cada servicio valida sus propios parametros antes de calcular"""
        pass

    @abstractmethod
    def calcular_costo(self, horas):
        """calculo base sin extras"""
        pass

    # metodos concretos (polimorfismo con sobrescritura)

    def resumen_costo(self, horas, con_iva=False, descuento=0.0):
        """
        version sobrecargada del calculo:
        - sin parametros extra: solo base
        - con con_iva=True: agrega iva
        - con descuento: aplica porcentaje de descuento
        esto simula sobrecarga de metodos en python
        """
        # primero valido
        self.validar_parametros(horas)

        if descuento < 0 or descuento > 1:
            raise CalculoInconsistenteError(f"El descuento {descuento} debe estar entre 0 y 1")

        subtotal   = self.calcular_costo(horas)
        iva_valor  = round(subtotal * IVA, 2) if con_iva else 0.0
        desc_valor = round(subtotal * descuento, 2)
        total      = round(subtotal + iva_valor - desc_valor, 2)

        if total < 0:
            raise CalculoInconsistenteError("El total no puede ser negativo")

        return {
            "subtotal":   subtotal,
            "iva":        iva_valor,
            "descuento":  desc_valor,
            "total":      total
        }

    # otra variante del calculo: precio con solo iva (sin descuento)
    def calcular_con_iva(self, horas):
        return self.resumen_costo(horas, con_iva=True)

    # variante: con descuento fijo del 10%
    def calcular_con_descuento(self, horas):
        return self.resumen_costo(horas, descuento=0.10)

    # getters

    @property
    def codigo(self):
        return self._codigo

    @property
    def nombre(self):
        return self._nombre

    @property
    def precio_hora(self):
        return self._precio_hora

    @property
    def disponible(self):
        return self._disponible

    def activar(self):
        self._disponible = True
        registrar_info(f"Servicio activado: {self._nombre}")

    def desactivar(self):
        self._disponible = False
        registrar_advertencia(f"Servicio desactivado: {self._nombre}")

    def _verificar_disponibilidad(self):
        if not self._disponible:
            raise ServicioNoDisponibleError(self._nombre)

    def __str__(self):
        return self.describir()


# servicio 1: ReservaSala

class ReservaSala(Servicio):
    """
    servicio de reserva de salas de reuniones.
    tiene capacidad maxima y opcion de videobeam
    """

    def __init__(self, codigo, nombre, precio_hora, capacidad_max):
        super().__init__(codigo, nombre, precio_hora)
        if capacidad_max <= 0:
            raise SistemaFJError("La capacidad maxima debe ser mayor a 0")
        self._capacidad_max = capacidad_max

    def validar_parametros(self, horas, **kwargs):
        self._verificar_disponibilidad()
        if horas <= 0:
            raise ParametroFaltanteError("horas debe ser mayor a 0")
        if horas > 12:
            raise SistemaFJError("No se puede reservar la sala por mas de 12 horas seguidas")
        personas = kwargs.get("personas", 1)
        if personas > self._capacidad_max:
            raise SistemaFJError(
                f"La sala '{self._nombre}' tiene capacidad para {self._capacidad_max} personas, "
                f"no para {personas}"
            )

    def calcular_costo(self, horas):
        # si son mas de 4 horas hay un pequeno descuento del 5%
        base = self._precio_hora * horas
        if horas > 4:
            base = base * 0.95
        return round(base, 2)

    def describir(self):
        estado = "disponible" if self._disponible else "no disponible"
        return (f"[SALA] {self._codigo} - {self._nombre} | "
                f"${self._precio_hora:,.0f}/hora | cap. {self._capacidad_max} personas | {estado}")


# servicio 2: AlquilerEquipo

class AlquilerEquipo(Servicio):
    """
    alquiler de equipos como portatiles, proyectores, etc.
    cobra un seguro adicional si el equipo es de alto valor
    """

    def __init__(self, codigo, nombre, precio_hora, valor_equipo):
        super().__init__(codigo, nombre, precio_hora)
        if valor_equipo <= 0:
            raise SistemaFJError("El valor del equipo debe ser mayor a 0")
        self._valor_equipo = valor_equipo
        # si el equipo vale mas de 3 millones se cobra seguro
        self._requiere_seguro = valor_equipo > 3_000_000

    def validar_parametros(self, horas, **kwargs):
        self._verificar_disponibilidad()
        if horas <= 0:
            raise ParametroFaltanteError("horas debe ser mayor a 0")
        if horas > 48:
            raise SistemaFJError("El alquiler no puede superar las 48 horas")

    def calcular_costo(self, horas):
        base = self._precio_hora * horas
        # si requiere seguro se cobra el 2% del valor del equipo
        if self._requiere_seguro:
            base += self._valor_equipo * 0.02
        return round(base, 2)

    def describir(self):
        seguro = "con seguro" if self._requiere_seguro else "sin seguro"
        estado = "disponible" if self._disponible else "no disponible"
        return (f"[EQUIPO] {self._codigo} - {self._nombre} | "
                f"${self._precio_hora:,.0f}/hora | {seguro} | {estado}")


# servicio 3: AsesoriaTecnica

class AsesoriaTecnica(Servicio):
    """
    asesoria especializada. el precio varia segun el nivel del asesor:
    junior, senior o experto
    """

    NIVELES = {
        "junior":  1.0,   # sin recargo
        "senior":  1.5,   # 50% mas
        "experto": 2.2    # 120% mas
    }

    def __init__(self, codigo, nombre, precio_hora, nivel="junior"):
        super().__init__(codigo, nombre, precio_hora)
        nivel = nivel.lower().strip()
        if nivel not in self.NIVELES:
            raise SistemaFJError(f"Nivel invalido: '{nivel}'. Use: junior, senior o experto")
        self._nivel = nivel

    def validar_parametros(self, horas, **kwargs):
        self._verificar_disponibilidad()
        if horas <= 0:
            raise ParametroFaltanteError("horas debe ser mayor a 0")
        # las asesorias se cobran en bloques de media hora
        if (horas * 2) != int(horas * 2):
            raise SistemaFJError("Las horas de asesoria deben ser multiplos de 0.5")

    def calcular_costo(self, horas):
        multiplicador = self.NIVELES[self._nivel]
        return round(self._precio_hora * horas * multiplicador, 2)

    def describir(self):
        estado = "disponible" if self._disponible else "no disponible"
        return (f"[ASESORIA] {self._codigo} - {self._nombre} | "
                f"${self._precio_hora:,.0f}/hora | nivel: {self._nivel} | {estado}")


# repositorio de servicios

class RepositorioServicios:
    """almacena todos los servicios en memoria"""

    def __init__(self):
        self._servicios = {}

    def agregar(self, servicio):
        if not isinstance(servicio, Servicio):
            raise SistemaFJError("Solo se pueden agregar objetos de tipo Servicio")
        if servicio.codigo in self._servicios:
            raise SistemaFJError(f"Ya existe un servicio con codigo {servicio.codigo}")
        self._servicios[servicio.codigo] = servicio
        registrar_info(f"Servicio registrado: {servicio.nombre}")

    def buscar(self, codigo):
        from excepciones import ServicioNoEncontradoError
        codigo = str(codigo).strip()
        if codigo not in self._servicios:
            raise ServicioNoEncontradoError(codigo)
        return self._servicios[codigo]

    def listar_todos(self):
        return list(self._servicios.values())
