// Textos y etiquetas de la interfaz. El cálculo del avance lo hace el backend (patrones Strategy y Factory Method).

export const CATS = { libro: 'Libro', pelicula: 'Película', videojuego: 'Videojuego' }
export const CATS_PL = { libro: 'Libros', pelicula: 'Películas', videojuego: 'Videojuegos' }
export const ESTADOS = { pendiente: 'Pendiente', en_progreso: 'En progreso', terminado: 'Terminado' }
export const CREADOR = { libro: 'Autor', pelicula: 'Director', videojuego: 'Estudio' }

export function avance(item) {
  const { categoria, valor = 0, total = 100, porcentaje = 0 } = item
  if (categoria === 'libro') return { etiqueta: `Página ${valor} de ${total} · ${porcentaje} %`, unidad: `Página actual (de ${total})`, tope: total, paso: 10 }
  if (categoria === 'pelicula') return { etiqueta: `Minuto ${valor} de ${total} · ${porcentaje} %`, unidad: `Minuto actual (de ${total})`, tope: total, paso: 15 }
  return { etiqueta: `${porcentaje} % completado`, unidad: 'Porcentaje completado (0 a 100)', tope: 100, paso: 10 }
}

export function primerError(data) {
  if (!data) return 'Algo salió mal. Intenta de nuevo.'
  if (typeof data === 'string') return data
  return Object.values(data)[0]
}
