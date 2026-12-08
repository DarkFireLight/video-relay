#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author: David Padilla.
Versión: 1.5

subir_a_telegram.py  (versión MTProto / Telethon — admite archivos de hasta 4 GB)

Sube un archivo a un grupo/súper grupo de Telegram usando TU cuenta de usuario
(vía MTProto), por lo que no se aplica el límite de 50 MB de la Bot API.

Funciona también con los HILOS (topics / "General" + temas) de los súper
grupos con foro activado: basta con pasar el ID del hilo como tercer argumento
y todo (etiqueta + archivo) cae dentro de ese hilo.

El programa recibe:
  1. La ruta del archivo a subir.

Orden dentro del grupo:
  - Primero se envía la cadena (con su #) como mensaje de texto.
  - Después se sube el archivo.
  Así, la etiqueta aparece ANTES que el archivo en el chat.

Al terminar, la misma cadena se guarda (apéndida) en un archivo de texto,
etiquetas.txt, situado en el mismo directorio de este script.

Dependencia:
  pip install telethon

Configuración (al inicio de este archivo):
  API_ID y API_HASH: los creas en https://my.telegram.org -> API development tools
  PHONE: tu número en formato internacional (506... para Costa Rica, sin + ni espacios)
  CHAT:  el @usuario de tu grupo (si lo tiene) o su nombre exacto.

Uso:
  python subir_a_telegram.py "ruta/del/archivo.iso"

Nota: la PRIMERA ejecución te pedirá el código que Telegram envía por SMS
(y tu clave de 2FA, si la tienes). Después se guarda la sesión en
telegram_session y las siguientes ejecuciones son directas.
"""

import os
import sys
from pathlib import Path

from telethon.sync import TelegramClient
from telethon.tl.types import DocumentAttributeVideo
from LoggerMod import Logger

# ============================== CONFIGURACIÓN ==============================
# Los obtienes en https://my.telegram.org  -> API development tools
API_ID = int(os.environ['API_ID'])          # <-- reemplaza por el tuyo (número entero)
API_HASH = os.environ['APP_HASH']   # <-- reemplaza por el tuyo

# Tu número de teléfono, en formato internacional: sin + y sin espacios.
PHONE = int(os.environ['PHONE_NUMBER'])

# El grupo: su @usuario (si lo tiene) o su nombre exacto tal como lo ves en Telegram.
CHAT = int(os.environ['CHAT_ID'])          

# Nombre del archivo de registro que se crea junto al script.
NOMBRE_REGISTRO = "Registro de uploads.txt"

# Archivo de sesión de Telegram (se crea en la primera ejecución y se reutiliza).
NOMBRE_SESION = "telegram_session"

# Constante que contiene el ID del thread del grupo de Telegram a donde se enviarán los archivos a subir.
ID_HILO = int(os.environ['THREAD_ID'])
# ============================================================================


def main() -> None:

    # Argumentos: ruta, etiqueta y (opcional) ID del hilo.
    if len(sys.argv) not in (3, 2):

        Logger.error('Uso: python subir_a_telegram.py <ruta_del_archivo>')
        sys.exit(1)

    ruta = sys.argv[1]
    b_is_latino = None #Flag to determine if the label should say it is in Spanish Latino or leave it untouched.

    # Segmento en donde se tratará la cadena de ruta del video para extraer una cadena identificadora y así generar un hash para su búsqueda
    i_indice_inicial = i_indice_final = ruta.find('/') #The first slash character index from left to right is located and assigned
    def fn_localizar_penultimo_slash(

        i_inicio: int
        ,i_final: int

    ) -> int:

        while ruta.find('/', i_inicio + 1, i_final) != -1:
         i_inicio = ruta.find('/', i_inicio + 1, i_final) 
        return i_inicio

    # End of inner function that looks for the previous slash before the last one
    while ruta.find('/', i_indice_final + 1) != -1:
     i_indice_final = ruta.find('/', i_indice_final + 1) 
    i_indice_inicial = fn_localizar_penultimo_slash(

        i_indice_inicial
        ,i_indice_final

    )# End of calling method
    if ruta[i_indice_inicial + 1 : i_indice_final] == 'Latino':

        i_indice_final = i_indice_inicial 
        i_indice_inicial = 0
        b_is_latino = True
        i_indice_inicial = fn_localizar_penultimo_slash(

            i_indice_inicial
            ,i_indice_final

        )# End of calling method
    # End of if block that ensures no hashtab Latino is sent to identify any Video
    etiqueta = '#' + ruta[i_indice_inicial + 1 : i_indice_final]\
        .replace(' ', '_')\
        .replace(',', '_')\
        .replace('-', '_')\
        .replace("'", '_')\
        .replace('?', '_')\
        .replace('!', '_')\
        .replace('\\', '_')
    if b_is_latino:
     etiqueta = etiqueta + '\n\nAudio Latino'

    # El archivo debe existir.
    if not os.path.isfile(ruta):

        Logger.error(f"✗ No existe el archivo '{ruta}'.")
        sys.exit(2)

    if API_ID is None or API_HASH is None:
        Logger.error("✗ Define API_ID, API_HASH y PHONE (y CHAT) al inicio del script "
              "antes de usarlo.")
        sys.exit(3)

    try:

        client = TelegramClient(NOMBRE_SESION, API_ID, API_HASH)
        with client:
            # Primera vez: pide el código SMS (y la clave 2FA, si la tienes).
            # En ejecuciones siguientes usa la sesión guardada y no pide nada.
            Logger.info(f'Starting connection using phone number -> {PHONE}')
            client.start(phone=PHONE)

            # reply_to=ID_HILO apunta el envío al hilo; si es None, va a General.
            # 1) Primero la etiqueta (con #), 2) después el archivo.
            client.send_message(CHAT, etiqueta, reply_to=ID_HILO)
            Logger.info(f"✓ Etiqueta '{etiqueta}' enviada!")

            client.send_file(

                CHAT
                ,ruta
                ,attributes=[
                    DocumentAttributeVideo(

                        duration=0,
                        w=0,
                        h=0,
                        round_message=False,
                        supports_streaming=True

                    )# End of DocumentAttributeVideo definition
                ]# End of attributes parameter
                ,reply_to=ID_HILO

            )  # End of send_file method calling
            Logger.info("✓ Archivo subido -> " + ruta)

    # End of try block
    except Exception as error:

        Logger.error(f"Todo se fue a la ñonga!! El detalle del error es el siguiente:\n\n{error}\n")
        sys.exit(69) #Código de error para errores genéricos no tratados de manera diferenciada.

    # End of Exception block
    # 3) Registrar la etiqueta en un archivo de texto junto al script.
    destino = Path(__file__).resolve().parent / NOMBRE_REGISTRO
    with open(destino, "a", encoding="utf-8") as f:
     f.write(ruta + f"\nEtiqueta usada -> '{etiqueta}'" + "\n\n")
    Logger.info(f"✓ Etiqueta registrada en: {destino}")
    Logger.info("Listo.")
    sys.exit(0) # Successfull program termination code


if __name__ == "__main__":
    main()
