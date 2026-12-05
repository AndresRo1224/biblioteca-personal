import { describe, it, expect } from 'vitest'
import { crearEstrategia, estadoSegunAvance, PorPaginas, PorMinutos, PorPorcentaje } from './progreso.js'

describe('Factory Method', () => {
  it('crea la estrategia según la categoría', () => {
    expect(crearEstrategia({ categoria: 'libro', total: 300 })).toBeInstanceOf(PorPaginas)
    expect(crearEstrategia({ categoria: 'pelicula', total: 90 })).toBeInstanceOf(PorMinutos)
    expect(crearEstrategia({ categoria: 'videojuego' })).toBeInstanceOf(PorPorcentaje)
  })
})

describe('Strategy', () => {
  it('libro: página 120 de 300 es 40 %', () => expect(new PorPaginas(300).porcentaje(120)).toBe(40))
  it('película: minuto 45 de 90 es 50 %', () => expect(new PorMinutos(90).porcentaje(45)).toBe(50))
  it('videojuego: el porcentaje se toma directo', () => expect(new PorPorcentaje().porcentaje(60)).toBe(60))
  it('nunca pasa de 100 ni baja de 0', () => {
    expect(new PorPaginas(100).porcentaje(150)).toBe(100)
    expect(new PorPaginas(100).porcentaje(-5)).toBe(0)
  })
})

describe('Reglas de estado', () => {
  it('sin avance queda pendiente', () => expect(estadoSegunAvance(0, 0)).toBe('pendiente'))
  it('el primer avance lo pasa a en progreso', () => expect(estadoSegunAvance(10, 30)).toBe('en_progreso'))
  it('al 100 % queda terminado', () => expect(estadoSegunAvance(100, 300)).toBe('terminado'))
})
