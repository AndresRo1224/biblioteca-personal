"""Patrón Facade: ServicioBiblioteca ofrece a la API operaciones sencillas y
esconde las validaciones, las reglas de estado y el acceso a los datos."""
import time

from ..dominio.progreso import crear_estrategia, estado_segun_avance
from ..persistencia.repositorios import RepositorioContenidos
from .errores import ErrorNegocio

NO_ENCONTRADO = "El contenido no existe o pertenece a otro usuario."


def a_json(doc):
    return {
        "id": str(doc["_id"]), "categoria": doc["categoria"], "titulo": doc["titulo"],
        "creador": doc.get("creador", ""), "anio": doc.get("anio") or "", "genero": doc.get("genero", ""),
        "plataforma": doc.get("plataforma", ""), "total": doc.get("total"), "valor": doc.get("valor", 0),
        "porcentaje": doc.get("porcentaje", 0), "estado": doc["estado"],
        "calificacion": doc.get("calificacion", 0), "resena": doc.get("resena", ""), "creado": doc.get("creado", 0),
    }


class ServicioBiblioteca:
    def __init__(self, usuario_id):
        self.usuario_id = usuario_id
        self.repo = RepositorioContenidos()

    def _buscar(self, contenido_id):
        doc = self.repo.obtener(self.usuario_id, contenido_id)
        if not doc:
            raise ErrorNegocio(404, NO_ENCONTRADO)
        return doc

    def listar(self, filtros):
        return [a_json(d) for d in self.repo.listar(self.usuario_id, filtros)]

    def obtener(self, contenido_id):
        return a_json(self._buscar(contenido_id))

    def registrar_contenido(self, datos):
        doc = {**datos, "usuario_id": self.usuario_id, "valor": 0, "porcentaje": 0, "estado": "pendiente",
               "calificacion": 0, "resena": "", "creado": int(time.time() * 1000)}
        if doc["categoria"] == "videojuego":
            doc["total"] = 100
        return a_json(self.repo.crear(doc))

    def editar(self, contenido_id, datos):
        actual = self._buscar(contenido_id)
        datos = {k: v for k, v in datos.items() if k != "categoria"}  # la categoría no cambia
        if actual["categoria"] == "videojuego":
            datos["total"] = 100
        nuevo = {**actual, **datos}
        e = crear_estrategia(nuevo)
        valor = min(actual.get("valor", 0), e.tope())
        porcentaje = e.porcentaje(valor)
        estado = actual["estado"] if valor == 0 else estado_segun_avance(porcentaje, valor)
        return a_json(self.repo.actualizar(self.usuario_id, contenido_id, {**datos, "valor": valor, "porcentaje": porcentaje, "estado": estado}))

    def eliminar(self, contenido_id):
        if not self.repo.eliminar(self.usuario_id, contenido_id):
            raise ErrorNegocio(404, NO_ENCONTRADO)

    def cambiar_estado(self, contenido_id, estado):
        self._buscar(contenido_id)
        return a_json(self.repo.actualizar(self.usuario_id, contenido_id, {"estado": estado}))

    def actualizar_progreso(self, contenido_id, valor):
        doc = self._buscar(contenido_id)
        e = crear_estrategia(doc)
        if valor < 0 or valor > e.tope():
            raise ErrorNegocio(400, {"valor": [f"El valor debe estar entre 0 y {e.tope()}."]})
        porcentaje = e.porcentaje(valor)
        cambios = {"valor": valor, "porcentaje": porcentaje, "estado": estado_segun_avance(porcentaje, valor)}
        return a_json(self.repo.actualizar(self.usuario_id, contenido_id, cambios))

    def valorar(self, contenido_id, calificacion, resena):
        self._buscar(contenido_id)
        return a_json(self.repo.actualizar(self.usuario_id, contenido_id, {"calificacion": calificacion, "resena": resena.strip()}))

    def eliminar_valoracion(self, contenido_id):
        self._buscar(contenido_id)
        self.repo.actualizar(self.usuario_id, contenido_id, {"calificacion": 0, "resena": ""})
