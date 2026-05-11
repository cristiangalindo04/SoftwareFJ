# logger.py
# modulo para registrar eventos y errores en un archivo de texto
# use logging de python que es lo mas comun para esto

import logging
import os
from datetime import datetime

# nombre del archivo donde se guardan los logs
ARCHIVO_LOG = "softwarefj_eventos.log"

# configuracion basica del logger
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)-8s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(ARCHIVO_LOG, encoding="utf-8"),
        logging.StreamHandler()  # tambien muestra en consola
    ]
)

log = logging.getLogger("SoftwareFJ")


def registrar_info(mensaje):
    log.info(mensaje)

def registrar_error(mensaje):
    log.error(mensaje)

def registrar_advertencia(mensaje):
    log.warning(mensaje)

def registrar_debug(mensaje):
    log.debug(mensaje)