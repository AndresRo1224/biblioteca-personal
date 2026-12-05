"""ServicioCatalogo: busca un título en los catálogos públicos y guarda el resultado en caché."""
import hashlib
import logging
import time

from django.core.cache import cache

from .fuentes import FUENTES

log = logging.getLogger("catalogo")

LIMITE = 6
DURACION_CACHE = 60 * 60 * 24     # un día para las búsquedas con respuesta
DURACION_CACHE_FALLO = 60         # un minuto si los catálogos fallaron, para reintentar pronto


def quitar_repetidos(sugerencias):
    vistas, salida = set(), []
    for s in sugerencias:
        clave = (s["titulo"].lower(), s["creador"].lower())
        if clave not in vistas:
            vistas.add(clave)
            salida.append(s)
    return salida


class ServicioCatalogo:
    def __init__(self, fuentes=None):
        self.fuentes = fuentes or FUENTES

    def buscar(self, categoria, texto):
        """Devuelve hasta seis sugerencias. Nunca lanza error: si ningún catálogo responde, devuelve []."""
        texto = " ".join(texto.split())
        clave = "catalogo:" + hashlib.sha1(f"{categoria}|{texto.lower()}".encode()).hexdigest()
        guardado = cache.get(clave)
        if guardado is not None:
            return guardado

        resultados, hubo_fallo = [], False
        for fuente in self.fuentes[categoria]:
            inicio = time.monotonic()
            try:
                resultados = quitar_repetidos(fuente.buscar(texto, LIMITE))[:LIMITE]
            except Exception as e:  # el catálogo no respondió o cambió su formato
                hubo_fallo = True
                log.warning("Catálogo %s sin respuesta para %r: %s", fuente.nombre, texto, e)
                continue
            log.info("Catálogo %s: %d resultados para %r en %d ms", fuente.nombre, len(resultados), texto,
                     (time.monotonic() - inicio) * 1000)
            if resultados:
                break

        cache.set(clave, resultados, DURACION_CACHE if resultados or not hubo_fallo else DURACION_CACHE_FALLO)
        return resultados
