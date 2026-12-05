# Biblioteca personal de entretenimiento – prototipo

Prototipo en React + Vite para la sustentación. Los datos se guardan en el navegador (localStorage); la versión final usa la API REST en Django y MongoDB Atlas.

Cuenta de prueba: laura.martinez@correo.com / biblioteca123

## Correr en el computador

    npm install
    npm run dev

## Publicar en Vercel

1. Subir esta carpeta a un repositorio de GitHub.
2. En vercel.com: Add New → Project → importar el repositorio.
3. Vercel detecta Vite solo (Build: `npm run build`, Output: `dist`). Clic en Deploy.

O desde la terminal, dentro de la carpeta: `npm i -g vercel` y luego `vercel --prod`.
