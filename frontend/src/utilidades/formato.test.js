import { describe, expect, it } from 'vitest'
import { avance, primerError } from './formato.js'
import { desdeApi, haciaApi } from '../api/cliente.js'

describe('Etiquetas de avance', () => {
  it('libro por páginas', () => expect(avance({ categoria: 'libro', valor: 120, total: 300, porcentaje: 40 }).etiqueta).toBe('Página 120 de 300 · 40 %'))
  it('película por minutos', () => expect(avance({ categoria: 'pelicula', valor: 45, total: 90, porcentaje: 50 }).unidad).toBe('Minuto actual (de 90)'))
  it('videojuego por porcentaje', () => expect(avance({ categoria: 'videojuego', valor: 60, porcentaje: 60 }).tope).toBe(100))
})

describe('Adaptación del JSON de la API', () => {
  const api = {
    id: 'a1', categoria: 'libro', titulo: 'Rayuela', creador: 'Julio Cortázar', anio: 1963, genero: 'Novela', total_paginas: 600,
    estado: 'en_progreso', progreso: { valor_actual: 45, porcentaje: 8, total: 600 }, valoracion: { calificacion: 4, resena: 'Buena' },
    fecha_creacion: '2026-12-05T10:00:00+00:00',
  }
  it('lee el progreso y la valoración incrustados', () => {
    const c = desdeApi(api)
    expect([c.valor, c.total, c.porcentaje, c.calificacion, c.resena]).toEqual([45, 600, 8, 4, 'Buena'])
  })
  it('envía el dato propio de cada categoría', () => {
    expect(haciaApi({ categoria: 'pelicula', titulo: 'Coco', total: '105', anio: '' })).toMatchObject({ duracion_minutos: 105, anio: null })
    expect(haciaApi({ categoria: 'videojuego', titulo: 'Minecraft', plataforma: 'PC' })).toMatchObject({ plataforma: 'PC' })
  })
  it('muestra el primer error de la API', () => expect(primerError({ titulo: 'El título es obligatorio.' })).toBe('El título es obligatorio.'))
})
