import { describe, expect, it } from 'vitest'
import { detalleSugerencia } from './BuscadorTitulo.jsx'

describe('detalle de una sugerencia', () => {
  it('muestra páginas, minutos o plataforma según la categoría', () => {
    expect(detalleSugerencia({ total_paginas: 417 })).toBe('417 páginas')
    expect(detalleSugerencia({ duracion_minutos: 169 })).toBe('169 min')
    expect(detalleSugerencia({ plataforma: 'Windows, Nintendo Switch' })).toBe('Windows, Nintendo Switch')
    expect(detalleSugerencia({})).toBe('')
  })
})
