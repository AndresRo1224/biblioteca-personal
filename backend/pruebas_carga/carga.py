"""Prueba de carga del RNF-01: con 20 usuarios simultáneos, el 95 % de las peticiones
debe responder en menos de 2 segundos.

Uso (solo usa la biblioteca estándar de Python):
    python pruebas_carga/carga.py --url https://<tu-api>.onrender.com/api --usuarios 20 --rondas 10

Antes de medir, haz una petición para despertar el servidor: la primera demora de Render
no cuenta para el RNF-01 (ver RNF-06).
"""
import argparse
import json
import statistics
import threading
import time
import urllib.error
import urllib.request


def peticion(metodo, url, cuerpo=None, token=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers={"Content-Type": "application/json"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            estado, texto = r.status, r.read()
    except urllib.error.HTTPError as e:
        estado, texto = e.code, e.read()
    return estado, (time.perf_counter() - inicio), (json.loads(texto) if texto else None)


def usuario_virtual(base, n, rondas, tiempos, errores):
    correo = f"carga.{int(time.time())}.{n}@prueba.com"
    estado, _, r = peticion("POST", f"{base}/auth/registro/", {"nombre": f"Carga {n}", "correo": correo, "contrasena": "prueba1234"})
    if estado != 201:
        errores.append(f"registro {estado}")
        return
    token = r["access"]
    estado, t, c = peticion("POST", f"{base}/contenidos/", {"categoria": "libro", "titulo": "Libro de carga", "total_paginas": 300}, token)
    tiempos.append(t)
    for i in range(rondas):
        for metodo, ruta, cuerpo in (("GET", "/contenidos/", None), ("GET", f"/contenidos/{c['id']}/", None),
                                     ("PUT", f"/contenidos/{c['id']}/progreso/", {"valor": (i + 1) * 10})):
            estado, t, _ = peticion(metodo, base + ruta, cuerpo, token)
            tiempos.append(t)
            if estado >= 400:
                errores.append(f"{metodo} {ruta} {estado}")
    peticion("DELETE", f"{base}/contenidos/{c['id']}/", token=token)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://127.0.0.1:8000/api")
    p.add_argument("--usuarios", type=int, default=20)
    p.add_argument("--rondas", type=int, default=10)
    a = p.parse_args()
    peticion("GET", a.url + "/")  # despierta el servidor
    tiempos, errores = [], []
    hilos = [threading.Thread(target=usuario_virtual, args=(a.url.rstrip("/"), n, a.rondas, tiempos, errores)) for n in range(a.usuarios)]
    inicio = time.perf_counter()
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    total = time.perf_counter() - inicio
    tiempos.sort()
    p95 = tiempos[int(len(tiempos) * 0.95) - 1] if tiempos else 0
    print(f"Peticiones: {len(tiempos)} en {total:.1f} s con {a.usuarios} usuarios simultáneos")
    print(f"Promedio: {statistics.mean(tiempos):.3f} s | Percentil 95: {p95:.3f} s | Máximo: {tiempos[-1]:.3f} s")
    print(f"Errores: {len(errores)}")
    print("RNF-01 CUMPLE" if p95 < 2 and not errores else "RNF-01 NO CUMPLE")


if __name__ == "__main__":
    main()
