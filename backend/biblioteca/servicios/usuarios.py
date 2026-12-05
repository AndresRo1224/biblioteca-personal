from django.contrib.auth.hashers import check_password, make_password
from pymongo.errors import DuplicateKeyError

from ..persistencia.repositorios import RepositorioUsuarios
from .errores import ErrorNegocio


class ServicioUsuarios:
    def __init__(self):
        self.repo = RepositorioUsuarios()

    def registrar(self, nombre, correo, contrasena):
        if self.repo.por_correo(correo):
            raise ErrorNegocio(400, {"correo": "Este correo ya está registrado."})
        try:
            return self.repo.crear(nombre.strip(), correo.strip(), make_password(contrasena))  # PBKDF2
        except DuplicateKeyError:
            raise ErrorNegocio(400, {"correo": "Este correo ya está registrado."})

    def autenticar(self, correo, contrasena):
        u = self.repo.por_correo(correo.strip())
        if not u or not check_password(contrasena, u["contrasena"]):
            raise ErrorNegocio(400, "Correo o contraseña incorrectos.")
        return u
