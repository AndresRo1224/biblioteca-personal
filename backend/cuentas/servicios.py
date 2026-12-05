from pymongo.errors import DuplicateKeyError

from biblioteca.dominio.modelo import Usuario
from config.errores import ErrorNegocio
from persistencia.repositorios import RepositorioUsuarios


class ServicioUsuarios:
    def __init__(self):
        self.repo = RepositorioUsuarios()

    def registrar(self, nombre, correo, contrasena):
        if self.repo.buscar_por_correo(correo):
            raise ErrorNegocio(400, {"correo": ["Este correo ya está registrado."]})
        try:
            return self.repo.crear(Usuario.nuevo(nombre, correo, contrasena))
        except DuplicateKeyError:
            raise ErrorNegocio(400, {"correo": ["Este correo ya está registrado."]})

    def autenticar(self, correo, contrasena):
        usuario = self.repo.buscar_por_correo(correo)
        if not usuario or not usuario.verificar_clave(contrasena):
            raise ErrorNegocio(400, "Correo o contraseña incorrectos.")
        return usuario
