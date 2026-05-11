# excepciones.py
# Aqui defino todas las excepciones propias del sistema
# las herede de Exception como dice la documentacion de python

class SistemaFJError(Exception):
    """error base de todo el sistema, los demas heredan de este"""
    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.mensaje = mensaje

    def __str__(self):
        return f"[SistemaFJ] {self.mensaje}"


class ClienteInvalidoError(SistemaFJError):
    """cuando los datos del cliente no sirven"""
    def __init__(self, campo, valor):
        self.campo = campo
        self.valor = valor
        super().__init__(f"El campo '{campo}' tiene un valor invalido: '{valor}'")


class ServicioNoEncontradoError(SistemaFJError):
    """cuando buscan un servicio que no existe"""
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"No existe ningun servicio con codigo: {codigo}")


class ReservaInvalidaError(SistemaFJError):
    """cuando hay algun problema al crear o confirmar una reserva"""
    def __init__(self, motivo):
        super().__init__(f"Reserva invalida: {motivo}")


class ServicioNoDisponibleError(SistemaFJError):
    """cuando el servicio existe pero no esta disponible"""
    def __init__(self, nombre_servicio):
        self.nombre_servicio = nombre_servicio
        super().__init__(f"El servicio '{nombre_servicio}' no esta disponible ahora mismo")


class ParametroFaltanteError(SistemaFJError):
    """cuando llaman una funcion sin los parametros que necesita"""
    def __init__(self, parametro):
        super().__init__(f"Falta el parametro requerido: '{parametro}'")


class CalculoInconsistenteError(SistemaFJError):
    """cuando los numeros del calculo de costos no cuadran"""
    def __init__(self, detalle):
        super().__init__(f"Error en el calculo: {detalle}")


class OperacionNoPermitidaError(SistemaFJError):
    """cuando intentan hacer algo que no esta permitido, ej: cancelar una reserva ya cancelada"""
    def __init__(self, operacion, razon):
        self.operacion = operacion
        super().__init__(f"No se puede '{operacion}': {razon}")