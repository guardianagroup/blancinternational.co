#!/usr/bin/env python3
"""Vigía: mantiene el diario al día.

GitHub casi nunca cumple su reloj de «cada 10 minutos» (comprobado el 10 dic. 2026: corría
1 o 2 veces al día). El vigía pide publicar el diario cada 15 minutos, para que el dólar,
las bolsas, los avisos de las entidades públicas y las fechas de las páginas no se queden viejos.

Ya NO lee fuentes de otros medios (dueño, 11 dic. 2026, 10:21: «Lo de las noticias esas
minuto a minuto, quítalo. No quiero que tengamos noticias de otros diarios»). El diario
solo publica noticias propias.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

MINUTOS = float(os.environ.get("VIGIA_MINUTOS", "55"))   # cuánto dura un turno
CADA = float(os.environ.get("VIGIA_CADA", "900"))        # segundos entre dos publicaciones pedidas: 15 minutos
BOGOTA = timezone(timedelta(hours=-5))


def log(*a):
    print(*a, flush=True)


def pedir_publicar(motivo):
    r = subprocess.run(["gh", "workflow", "run", "site.yml", "--ref", "main"], capture_output=True, text=True)
    log(("PUBLICAR  " if r.returncode == 0 else "ERROR al pedir publicar  ") + motivo + (" · " + r.stderr.strip() if r.returncode else ""))
    return r.returncode == 0


def main():
    fin = time.time() + MINUTOS * 60
    pedidas = 0
    while True:
        hora = datetime.now(BOGOTA).strftime("%H:%M")
        if pedir_publicar(f"{hora} · puesta al día de cada 15 minutos"):
            pedidas += 1
        if time.time() + CADA >= fin:
            break
        time.sleep(CADA)
    resto = fin - time.time()
    if resto > 0:
        time.sleep(resto)
    log(f"Fin del turno: {pedidas} publicaciones pedidas.")


if __name__ == "__main__":
    sys.exit(main())
