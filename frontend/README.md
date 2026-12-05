# Frontend · Biblioteca personal de entretenimiento

Interfaz en **React + Vite** con **React Router**. Se publica en Vercel.

## Rutas

| Pantalla | Ruta |
| --- | --- |
| Inicio de sesión | `/login` |
| Registro | `/registro` |
| Mi biblioteca | `/biblioteca` |
| Agregar contenido | `/contenidos/nuevo` |
| Detalle del contenido | `/contenidos/:id` |
| Editar contenido | `/contenidos/:id/editar` |

Las rutas de la biblioteca y de los contenidos están protegidas: sin una sesión activa, la aplicación redirige al inicio de sesión.

## Estructura

```
src/
├── api/cliente.js      Cliente de la API: token, renovación, tiempo máximo de espera y adaptación del JSON
├── vistas/             Acceso, Biblioteca, FormContenido, Detalle y NoEncontrado
├── componentes/        Componentes reutilizables y BuscadorTitulo (sugerencias de catálogos al escribir el título)
├── sesion.jsx          Estado de la sesión y manejo de errores 401
└── utilidades/         Etiquetas y textos de la interfaz
```

## Comandos

```bash
cd frontend
npm install
copy .env.example .env   # VITE_API_URL con la dirección de la API
npm run dev              # http://localhost:5173
npm test
npm run build
```

En Vercel, la carpeta raíz del proyecto es `frontend` y la variable `VITE_API_URL` apunta a la API en Render.
