# Backend · API REST de la biblioteca personal

API en **Django REST framework** con **MongoDB Atlas** (PyMongo) y autenticación con **Simple JWT**.

## Estructura

```
backend/
├── config/          Configuración, rutas y manejo de errores
├── cuentas/         Módulo de cuenta: registro, inicio de sesión y tokens (ServicioUsuarios)
├── biblioteca/      Catálogo, seguimiento y valoración
│   ├── dominio/     Modelo de dominio y estrategias de progreso
│   ├── servicios.py ServicioBiblioteca (Facade)
│   └── views.py     Endpoints REST
├── catalogo/        Búsqueda de títulos en catálogos públicos (Open Library y Wikidata)
├── persistencia/    ConexionMongoDB (Singleton), repositorios, mapeo y migraciones
├── migraciones/     Scripts numerados de migración de datos
├── pruebas_carga/   Prueba de carga del RNF-01
└── scripts/         Copias de seguridad con mongodump y mongorestore
```

| Capa | Componentes |
| --- | --- |
| Presentación | Endpoints REST (vistas y serializadores) y autenticación con tokens JWT |
| Negocio | `ServicioBiblioteca`, `ServicioUsuarios` y el modelo de dominio |
| Persistencia | `RepositorioUsuarios`, `RepositorioContenidos` y `ConexionMongoDB` |

Patrones de diseño: **Singleton** (`ConexionMongoDB`), **Factory Method** (`crear_estrategia()` de `Contenido`, redefinido en `Libro`, `Pelicula` y `Videojuego`), **Strategy** (`EstrategiaProgreso`: `PorPaginas`, `PorMinutos` y `PorPorcentaje`) y **Facade** (`ServicioBiblioteca`).

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/auth/registro/` | Crea una cuenta. No requiere token |
| POST | `/api/auth/login/` | Devuelve el token de acceso (5 min) y el de renovación (1 día) |
| POST | `/api/auth/token/refresh/` | Entrega un token de acceso nuevo |
| GET | `/api/contenidos/` | Lista los contenidos del usuario (`q`, `categoria`, `estado`) |
| POST | `/api/contenidos/` | Registra un contenido como pendiente y con 0 % |
| GET, PUT, DELETE | `/api/contenidos/{id}/` | Consulta, edita o elimina un contenido |
| PATCH | `/api/contenidos/{id}/estado/` | Cambia el estado manualmente |
| PUT | `/api/contenidos/{id}/progreso/` | Registra el avance y recalcula el porcentaje y el estado |
| PUT, DELETE | `/api/contenidos/{id}/valoracion/` | Crea, edita o elimina la calificación y la reseña |
| GET | `/api/catalogo/buscar/?categoria=libro&q=rayuela` | Sugerencias de títulos para completar el formulario (máximo 60 consultas por minuto) |
| GET | `/api/` | Estado del servicio |

## Instalación

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # macOS o Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # completar los valores
python manage.py sembrar_demo    # aplica las migraciones y crea la cuenta de prueba
python manage.py runserver
```

Cuenta de prueba: `laura.martinez@correo.com` / `biblioteca123`.

## Pruebas

```bash
coverage run manage.py test
coverage report
```

## Catálogos externos

Al escribir el título de un contenido nuevo, el frontend consulta `/api/catalogo/buscar/` y la API busca en catálogos públicos que no piden clave de acceso:

| Categoría | Catálogo |
| --- | --- |
| Libro | Open Library y Wikidata a la vez: se usa Open Library si responde en 4 segundos, porque trae el número de páginas; si no, Wikidata |
| Película | Wikidata |
| Videojuego | Wikidata |

Cada catálogo se adapta al mismo formato de sugerencia (título, creador, año, género, imagen y páginas, minutos o plataforma). Las respuestas se guardan en caché un día, cada consulta espera como máximo 5 segundos y, si ningún catálogo responde, la API devuelve una lista vacía y el formulario se llena a mano. Para revisar la conexión con los catálogos: `python manage.py probar_catalogo`.

## Migraciones de datos

Cada documento guarda `version_esquema`. Los cambios de estructura se hacen con scripts numerados en `migraciones/`, cada uno con una función `aplicar(db)`. Se ejecutan con `python manage.py migrar` y quedan registrados en la colección `migraciones_aplicadas`. Antes de migrar en producción, hacer una copia con `scripts/respaldar.sh`.

## Rendimiento y escalabilidad

```bash
python pruebas_carga/carga.py --url https://<api>.onrender.com/api --usuarios 20   # RNF-01
MONGODB_DB_NAME=biblioteca_carga python manage.py cargar_datos_prueba              # RNF-07: 50 usuarios × 500 registros
```

## Publicación en Render

`render.yaml` describe el servicio. Variables de entorno: `SECRET_KEY`, `DEBUG=False`, `MONGODB_URI`, `MONGODB_DB_NAME` y `CORS_ALLOWED_ORIGINS` con el dominio del frontend en Vercel.
