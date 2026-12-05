# API REST · Biblioteca personal de entretenimiento

Backend en **Django REST framework** con **MongoDB Atlas** (PyMongo) y autenticación con **tokens JWT**.

## Arquitectura en capas

| Capa | Carpeta | Contenido |
| --- | --- | --- |
| Presentación | `biblioteca/api/` | Endpoints, serializadores (validación) y autenticación JWT |
| Negocio | `biblioteca/servicios/`, `biblioteca/dominio/` | `ServicioBiblioteca` (Facade), `ServicioUsuarios`, estrategias de progreso (Strategy y Factory Method) |
| Persistencia | `biblioteca/persistencia/` | `ConexionMongoDB` (Singleton) y repositorios |

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/auth/registro/` | Crea una cuenta y devuelve los tokens |
| POST | `/api/auth/login/` | Devuelve el token de acceso (5 min) y el de renovación (1 día) |
| POST | `/api/auth/token/refresh/` | Entrega un token de acceso nuevo |
| GET | `/api/contenidos/` | Lista los contenidos del usuario (`q`, `categoria`, `estado`) |
| POST | `/api/contenidos/` | Registra un contenido como pendiente y con 0 % |
| GET, PUT, DELETE | `/api/contenidos/{id}/` | Consulta, edita o elimina un contenido |
| PATCH | `/api/contenidos/{id}/estado/` | Cambia el estado manualmente |
| PUT | `/api/contenidos/{id}/progreso/` | Registra el avance y recalcula porcentaje y estado |
| PUT, DELETE | `/api/contenidos/{id}/valoracion/` | Guarda o elimina la calificación y la reseña |

Códigos: 200, 201, 204, 400 (datos no válidos), 401 (sin token o vencido) y 404 (no existe o es de otro usuario).

## Correr en el computador

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # macOS o Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env       # completar MONGODB_URI; sin ella se usa una base en memoria
python manage.py sembrar_demo
python manage.py runserver
```

## Pruebas

```bash
USAR_MONGOMOCK=True coverage run manage.py test biblioteca
coverage report --include="biblioteca/*" --omit="biblioteca/tests/*"
```

10 pruebas de la API y del dominio, con una cobertura del 93 % (la meta del RNF-09 es 60 %).

## Publicar en Render

El archivo `render.yaml` de la raíz crea el servicio. En Render: **New → Blueprint**, elegir este repositorio y escribir `MONGODB_URI` con la cadena de conexión de MongoDB Atlas. La cuenta de prueba (`laura.martinez@correo.com` / `biblioteca123`) se crea sola al arrancar.
