# main.py
# programa principal de SoftwareFJ
# demuestra el funcionamiento del sistema con casos validos e invalidos

from entidades import Cliente, RepositorioClientes
from servicios import ReservaSala, AlquilerEquipo, AsesoriaTecnica, RepositorioServicios
from reservas import Reserva, RepositorioReservas
from excepciones import (SistemaFJError, ClienteInvalidoError,
                          ServicioNoEncontradoError, ReservaInvalidaError,
                          OperacionNoPermitidaError)
from logger import registrar_info, registrar_error, registrar_advertencia

# repositorios globales
repo_clientes  = RepositorioClientes()
repo_servicios = RepositorioServicios()
repo_reservas  = RepositorioReservas()


# utilidades de presentacion

def titulo(texto):
    print(f"\n{'─'*60}")
    print(f"  {texto}")
    print(f"{'─'*60}")

def ok(texto):
    print(f"  ✓ {texto}")

def fallo(texto):
    print(f"  ✗ {texto}")

def subtitulo(texto):
    print(f"\n  >> {texto}")



# OPERACION 1 – registro de clientes


def op1_registrar_clientes():
    titulo("OPERACION 1 – Registro de Clientes Validos")

    datos_validos = [
        ("1065930515", "Samuel David Jimenez Serna",   "samuel.jimenez@softwarefj.com",  "3001065515"),
        ("49652542",   "Nilva Rosa Campo Pena",        "nilva.campo@softwarefj.com",     "3104965254"),
        ("1065444601", "Patricia Serna Campo",         "patricia.serna@softwarefj.com",  "3214446011"),
        ("18918068",   "Hugo Enrique Serna Arango",    "hugo.serna@softwarefj.com",      "3001891806"),
        ("1065801861", "Jean Carlos Arenillas Trigos", "jean.arenillas@softwarefj.com",  "3016580186"),
    ]

    for cedula, nombre, email, tel in datos_validos:
        try:
            c = Cliente(cedula, nombre, email, tel)
            repo_clientes.agregar(c)
        except SistemaFJError as e:
            fallo(str(e))
            registrar_error(str(e))
        else:
            ok(c.describir())

    # ahora pruebo con datos invalidos para ver que las excepciones funcionan
    subtitulo("Intentos con datos invalidos:")

    datos_invalidos = [
        ("123",         "Pedro",          "correo_malo",       "123"),         # todo malo
        ("1065930515",  "Carlos Valido",  "otro@email.com",    "3009999999"),  # cedula duplicada
        ("CC9990001",   "Ana123 Garcia",  "ana@correo.com",    "3001112233"),  # nombre con numeros
        ("CC9990002",   "Marco Polo",     "sindominio@",       "3001112244"),  # email invalido
    ]

    for cedula, nombre, email, tel in datos_invalidos:
        try:
            c = Cliente(cedula, nombre, email, tel)
            repo_clientes.agregar(c)
        except ClienteInvalidoError as e:
            fallo(f"ClienteInvalidoError: {e}")
            registrar_error(str(e))
        except SistemaFJError as e:
            fallo(f"SistemaFJError: {e}")
            registrar_error(str(e))


# OPERACION 2 – registro de servicios

def op2_registrar_servicios():
    titulo("OPERACION 2 – Registro de Servicios")

    servicios = [
        ReservaSala  ("SALA-A",    "Sala Innovacion",        80_000,  20),
        ReservaSala  ("SALA-B",    "Sala Ejecutiva",        120_000,   8),
        AlquilerEquipo("EQ-001",   "Portatil Dell XPS",      15_000,  4_500_000),
        AlquilerEquipo("EQ-002",   "Proyector Epson",         8_000,  1_200_000),
        AsesoriaTecnica("AS-001",  "Asesoria Cloud AWS",     90_000,  "senior"),
        AsesoriaTecnica("AS-002",  "Asesoria IA y Machine Learning", 110_000, "experto"),
        AsesoriaTecnica("AS-003",  "Soporte tecnico basico",  40_000, "junior"),
    ]

    for srv in servicios:
        try:
            repo_servicios.agregar(srv)
        except SistemaFJError as e:
            fallo(str(e))
            registrar_error(str(e))
        else:
            ok(srv.describir())

    # intento con precio invalido
    subtitulo("Intentos invalidos:")
    try:
        malo = ReservaSala("SALA-X", "Sala Mala", -5000, 10)
    except SistemaFJError as e:
        fallo(f"Servicio invalido rechazado: {e}")



# OPERACION 3 – calculos de costos con variantes (metodos sobrecargados)


def op3_calcular_costos():
    titulo("OPERACION 3 – Calculo de Costos con Variantes")

    codigos  = ["SALA-A", "EQ-001", "AS-001", "AS-002"]
    configs  = [
        {"horas": 2,   "extra": {}},
        {"horas": 3,   "extra": {"con_iva": True}},
        {"horas": 3,   "extra": {"con_iva": True, "descuento": 0.10},
         "desc": "Con IVA + 10% descuento"},
    ]

    for codigo in codigos:
        try:
            srv = repo_servicios.buscar(codigo)
            subtitulo(f"Servicio: {srv.nombre}")
            for cfg in configs:
                try:
                    resumen = srv.resumen_costo(cfg["horas"], **cfg["extra"])
                    desc    = cfg.get("desc", f"{cfg['horas']}h")
                    ok(
                        f"{desc:35s} → "
                        f"Subtotal: ${resumen['subtotal']:>10,.0f} | "
                        f"IVA: ${resumen['iva']:>8,.0f} | "
                        f"Desc: ${resumen['descuento']:>8,.0f} | "
                        f"TOTAL: ${resumen['total']:>10,.0f}"
                    )
                except SistemaFJError as e:
                    fallo(str(e))
                    registrar_error(str(e))
        except ServicioNoEncontradoError as e:
            fallo(str(e))
            registrar_error(str(e))

    # caso con descuento invalido
    subtitulo("Descuento invalido (fuera de rango):")
    try:
        srv = repo_servicios.buscar("SALA-A")
        srv.resumen_costo(2, descuento=1.5)
    except SistemaFJError as e:
        fallo(f"Error capturado correctamente: {e}")



# OPERACION 4 – creacion y ciclo completo de reservas


def op4_ciclo_reservas():
    titulo("OPERACION 4 – Ciclo Completo de Reservas")

    # tomo clientes y servicios ya registrados
    samuel    = repo_clientes.buscar("1065930515")
    nilva     = repo_clientes.buscar("49652542")
    patricia  = repo_clientes.buscar("1065444601")
    hugo      = repo_clientes.buscar("18918068")

    sala_a = repo_servicios.buscar("SALA-A")
    eq001  = repo_servicios.buscar("EQ-001")
    as001  = repo_servicios.buscar("AS-001")
    as003  = repo_servicios.buscar("AS-003")

    subtitulo("Creando reservas validas:")
    reservas_ok = []

    casos = [
        (samuel,    sala_a, 3,   {}),
        (nilva,     eq001,  8,   {}),
        (patricia,  as001,  1.5, {}),
        (hugo,      as003,  2,   {}),
    ]

    for cliente, servicio, horas, kwargs in casos:
        try:
            r = Reserva(cliente, servicio, horas, **kwargs)
            repo_reservas.agregar(r)
            reservas_ok.append(r)
        except ReservaInvalidaError as e:
            fallo(str(e))
            registrar_error(str(e))
        else:
            ok(f"Reserva {r.id_reserva} creada para {cliente.nombre}")

    subtitulo("Confirmando y procesando reservas:")
    for r in reservas_ok:
        try:
            r.confirmar()
            resultado = r.procesar(con_iva=True, descuento=0.05)
        except (ReservaInvalidaError, OperacionNoPermitidaError, SistemaFJError) as e:
            fallo(str(e))
            registrar_error(str(e))
        else:
            ok(f"{r.id_reserva} procesada | total: ${resultado['total']:,.2f}")

    subtitulo("Intentando cancelar una reserva ya procesada (debe fallar):")
    if reservas_ok:
        try:
            reservas_ok[0].cancelar("prueba de cancelacion invalida")
        except OperacionNoPermitidaError as e:
            fallo(f"Bien rechazado: {e}")

    subtitulo("Ciclo con cancelacion valida:")
    try:
        r_cancel = Reserva(samuel, sala_a, 2)
        repo_reservas.agregar(r_cancel)
        r_cancel.confirmar()
        r_cancel.cancelar("el cliente cambio de opinion")
    except SistemaFJError as e:
        fallo(str(e))
    else:
        ok(f"Reserva {r_cancel.id_reserva} cancelada exitosamente")


# OPERACION 5 – encadenamiento de excepciones

def op5_encadenamiento_excepciones():
    titulo("OPERACION 5 – Encadenamiento de Excepciones")

    # desactivo un servicio y luego intento crear una reserva con el
    sala_b = repo_servicios.buscar("SALA-B")
    sala_b.desactivar()

    jean   = repo_clientes.buscar("1065801861")

    subtitulo("Reserva sobre servicio desactivado (encadenamiento):")
    try:
        r = Reserva(jean, sala_b, 2)
    except ReservaInvalidaError as e:
        fallo(f"ReservaInvalidaError: {e}")
        if e.__cause__:
            fallo(f"  Causa original: {e.__cause__}")
        registrar_error(str(e))

    # otro encadenamiento: servicio no encontrado al buscar
    subtitulo("Buscar servicio inexistente:")
    try:
        repo_servicios.buscar("CODIGO_FALSO")
    except ServicioNoEncontradoError as e:
        fallo(f"ServicioNoEncontradoError: {e}")
        registrar_error(str(e))

    # reactivar para no romper las demas operaciones
    sala_b.activar()


# OPERACION 6 – resumen final


def op6_resumen_final():
    titulo("OPERACION 6 – Resumen Final del Sistema")

    subtitulo(f"Clientes registrados: {repo_clientes.total()}")
    for c in repo_clientes.listar_todos():
        ok(c.describir())

    subtitulo(f"Servicios disponibles:")
    for s in repo_servicios.listar_todos():
        ok(s.describir())

    subtitulo(f"Reservas en el sistema:")
    for r in repo_reservas.listar_todas():
        print(r.describir())

    subtitulo("Reservas de Samuel Jimenez:")
    for r in repo_reservas.listar_por_cliente("1065930515"):
        ok(f"{r.id_reserva} | {r.estado}")


# PUNTO DE ENTRADA


if __name__ == "__main__":
    print("\n" + "═"*60)
    print("   SISTEMA DE GESTION SOFTWAREFJ")
    print("   Ejercicio POO – Excepciones Avanzadas")
    print("═"*60)
    operaciones = [
        op1_registrar_clientes,
        op2_registrar_servicios,
        op3_calcular_costos,
        op4_ciclo_reservas,
        op5_encadenamiento_excepciones,
        op6_resumen_final,
    ]

    for operacion in operaciones:
        try:
            operacion()
        except Exception as e:
            # por si algo inesperado explota, el sistema no se cae
            registrar_error(f"Error inesperado en {operacion.__name__}: {e}")
            fallo(f"Error inesperado: {e}")

    print("\n" + "═"*60)
    print("   Fin de la ejecucion. Ver softwarefj_eventos.log")
    print("═"*60 + "\n")
