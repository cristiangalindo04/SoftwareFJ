# reservas.py
# clase Reserva y su repositorio
# aqui se maneja la logica de confirmar, cancelar y procesar reservas

from excepciones import (ReservaInvalidaError, OperacionNoPermitidaError,
                         SistemaFJError, ServicioNoDisponibleError)
from logger import registrar_info, registrar_error, registrar_advertencia
from datetime import datetime


# estados posibles de una reserva
ESTADO_PENDIENTE   = "pendiente"
ESTADO_CONFIRMADA  = "confirmada"
ESTADO_CANCELADA   = "cancelada"
ESTADO_PROCESADA   = "procesada"


class Reserva:
    """
    representa una reserva de un cliente para un servicio.
    tiene su propio ciclo de vida: pendiente -> confirmada -> procesada
    o puede cancelarse en cualquier momento antes de procesarse
    """

    _contador = 1  # para generar ids automaticos

    def __init__(self, cliente, servicio, horas, **kwargs_servicio):
        # valido que los objetos sean correctos
        if cliente is None:
            raise ReservaInvalidaError("el cliente no puede ser None")
        if servicio is None:
            raise ReservaInvalidaError("el servicio no puede ser None")

        try:
            # valido los parametros del servicio antes de crear la reserva
            servicio.validar_parametros(horas, **kwargs_servicio)
        except ServicioNoDisponibleError as e:
            # encadenamiento de excepciones: la causa original se preserva
            raise ReservaInvalidaError(
                f"No se pudo crear la reserva porque el servicio no esta disponible"
            ) from e
        except SistemaFJError as e:
            raise ReservaInvalidaError(str(e)) from e

        self._id              = f"RES-{Reserva._contador:04d}"
        Reserva._contador    += 1
        self._cliente         = cliente
        self._servicio        = servicio
        self._horas           = horas
        self._kwargs_servicio = kwargs_servicio
        self._estado          = ESTADO_PENDIENTE
        self._fecha_creacion  = datetime.now()
        self._fecha_proceso   = None
        self._costo_final     = None

        registrar_info(f"Reserva creada: {self._id} | {cliente.nombre} | {servicio.nombre}")

    # propiedades

    @property
    def id_reserva(self):
        return self._id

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
    def costo_final(self):
        return self._costo_final

    # metodos del ciclo de vida
    def confirmar(self):
        """
        confirma la reserva si esta pendiente.
        usa try/except/else para separar el error del exito
        """
        try:
            if self._estado != ESTADO_PENDIENTE:
                raise OperacionNoPermitidaError(
                    "confirmar",
                    f"la reserva esta en estado '{self._estado}', no se puede confirmar"
                )
            # vuelvo a verificar disponibilidad del servicio
            if not self._servicio.disponible:
                raise ServicioNoDisponibleError(self._servicio.nombre)

        except OperacionNoPermitidaError as e:
            registrar_error(str(e))
            raise
        except ServicioNoDisponibleError as e:
            registrar_error(str(e))
            raise ReservaInvalidaError("El servicio ya no esta disponible") from e
        else:
            # solo se ejecuta si no hubo ninguna excepcion
            self._estado = ESTADO_CONFIRMADA
            registrar_info(f"Reserva confirmada: {self._id}")

    def cancelar(self, motivo="sin motivo"):
        """
        cancela la reserva. no se puede cancelar si ya fue procesada.
        usa try/except/finally para registrar siempre el intento
        """
        try:
            if self._estado == ESTADO_PROCESADA:
                raise OperacionNoPermitidaError(
                    "cancelar",
                    "la reserva ya fue procesada, no se puede cancelar"
                )
            if self._estado == ESTADO_CANCELADA:
                raise OperacionNoPermitidaError(
                    "cancelar",
                    "la reserva ya estaba cancelada"
                )
            self._estado = ESTADO_CANCELADA

        except OperacionNoPermitidaError as e:
            registrar_error(str(e))
            raise
        finally:
            # esto se ejecuta siempre, haya error o no
            registrar_advertencia(
                f"Intento de cancelacion en {self._id} | motivo: {motivo}"
            )

        registrar_info(f"Reserva cancelada: {self._id} | motivo: {motivo}")

    def procesar(self, con_iva=False, descuento=0.0):
        """
        procesa la reserva y calcula el costo final.
        solo se puede procesar si esta confirmada
        """
        try:
            if self._estado != ESTADO_CONFIRMADA:
                raise OperacionNoPermitidaError(
                    "procesar",
                    f"la reserva debe estar confirmada (estado actual: '{self._estado}')"
                )
            resumen = self._servicio.resumen_costo(
                self._horas,
                con_iva=con_iva,
                descuento=descuento
            )

        except OperacionNoPermitidaError:
            registrar_error(f"No se pudo procesar la reserva {self._id}")
            raise
        except SistemaFJError as e:
            # encadenamiento: el error de calculo se convierte en error de reserva
            registrar_error(f"Error al calcular costo de {self._id}: {e}")
            raise ReservaInvalidaError(f"Error en el procesamiento: {e}") from e
        else:
            # solo si todo salio bien
            self._costo_final  = resumen
            self._estado       = ESTADO_PROCESADA
            self._fecha_proceso = datetime.now()
            registrar_info(
                f"Reserva procesada: {self._id} | total: ${resumen['total']:,.2f}"
            )
        finally:
            # siempre se registra el intento de procesamiento
            registrar_advertencia(
                f"Intento de procesamiento: {self._id} | estado final: {self._estado}"
            )

        return self._costo_final

    def describir(self):
        lineas = [
            f"  Reserva : {self._id}",
            f"  Cliente : {self._cliente.nombre} ({self._cliente.cedula})",
            f"  Servicio: {self._servicio.nombre}",
            f"  Horas   : {self._horas}",
            f"  Estado  : {self._estado.upper()}",
            f"  Creada  : {self._fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')}",
        ]
        if self._costo_final:
            lineas.append(f"  Total   : ${self._costo_final['total']:,.2f}")
        return "\n".join(lineas)

    def __str__(self):
        return self.describir()


# repositorio de reservas¡

class RepositorioReservas:
    """guarda todas las reservas en memoria"""

    def __init__(self):
        self._reservas = {}

    def agregar(self, reserva):
        if not isinstance(reserva, Reserva):
            raise SistemaFJError("Solo se pueden agregar objetos de tipo Reserva")
        self._reservas[reserva.id_reserva] = reserva

    def buscar(self, id_reserva):
        if id_reserva not in self._reservas:
            raise SistemaFJError(f"No se encontro la reserva {id_reserva}")
        return self._reservas[id_reserva]

    def listar_por_cliente(self, cedula):
        return [r for r in self._reservas.values() if r.cliente.cedula == cedula]

    def listar_todas(self):
        return list(self._reservas.values())
