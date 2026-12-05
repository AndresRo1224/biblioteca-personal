"""Patrón Facade: ServicioBiblioteca ofrece a la API operaciones sencillas (registrar contenido,
actualizar progreso, calificar) y esconde las validaciones, las reglas de estado y el acceso a datos."""
from config.errores import ErrorNegocio
from persistencia.repositorios import RepositorioContenidos

from .dominio.modelo import ErrorDominio, crear_contenido

NO_ENCONTRADO = "El contenido no existe o pertenece a otro usuario."


class ServicioBiblioteca:
    def __init__(self, usuario_id):
        self.usuario_id = usuario_id
        self.repo = RepositorioContenidos()

    def _buscar(self, contenido_id):
        contenido = self.repo.buscar(contenido_id, self.usuario_id)
        if not contenido:
            raise ErrorNegocio(404, NO_ENCONTRADO)
        return contenido

    @staticmethod
    def _regla(funcion, *args):
        try:
            return funcion(*args)
        except ErrorDominio as e:
            raise ErrorNegocio(400, {e.campo: [e.mensaje]})

    def listar(self, filtros):
        return self.repo.listar(self.usuario_id, filtros)

    def obtener(self, contenido_id):
        return self._buscar(contenido_id)

    def registrar_contenido(self, datos):
        contenido = self._regla(lambda: crear_contenido(usuario_id=self.usuario_id, **datos))
        return self.repo.crear(contenido)

    def editar(self, contenido_id, datos):
        contenido = self._buscar(contenido_id)
        datos.pop("categoria", None)  # la categoría no cambia
        self._regla(lambda: contenido.actualizar_datos(**datos))
        return self.repo.guardar(contenido)

    def eliminar(self, contenido_id):
        # Al eliminar el contenido se borran también su progreso y su valoración (RF-04).
        if not self.repo.eliminar(contenido_id, self.usuario_id):
            raise ErrorNegocio(404, NO_ENCONTRADO)

    def cambiar_estado(self, contenido_id, estado):
        contenido = self._buscar(contenido_id)
        contenido.cambiar_estado(estado)
        return self.repo.guardar(contenido)

    def actualizar_progreso(self, contenido_id, valor):
        contenido = self._buscar(contenido_id)
        self._regla(contenido.registrar_avance, valor)
        return self.repo.guardar(contenido)

    def calificar(self, contenido_id, calificacion, resena=""):
        contenido = self._buscar(contenido_id)
        self._regla(contenido.valorar, calificacion, resena)
        return self.repo.guardar(contenido)

    def eliminar_valoracion(self, contenido_id):
        contenido = self._buscar(contenido_id)
        contenido.eliminar_valoracion()
        self.repo.guardar(contenido)
