// Patrones Strategy y Factory Method para calcular el avance, igual que en el backend:
// cada categoría tiene su propia forma de medir el progreso.

class EstrategiaProgreso {
  constructor(total) { this.total = total }
  tope() { return this.total }
  porcentaje(valor) {
    const t = this.tope()
    if (!t) return 0
    return Math.max(0, Math.min(100, Math.round((Number(valor) / t) * 100)))
  }
  etiqueta() { return '' }
  unidad() { return '' }
}

export class PorPaginas extends EstrategiaProgreso {
  etiqueta(valor) { return `Página ${valor} de ${this.total}` }
  unidad() { return `Página actual (de ${this.total})` }
}

export class PorMinutos extends EstrategiaProgreso {
  etiqueta(valor) { return `Minuto ${valor} de ${this.total}` }
  unidad() { return `Minuto actual (de ${this.total})` }
}

export class PorPorcentaje extends EstrategiaProgreso {
  constructor() { super(100) }
  etiqueta(valor) { return `${this.porcentaje(valor)} % completado` }
  unidad() { return 'Porcentaje completado (0 a 100)' }
}

// Factory Method: la categoría decide qué estrategia usar.
export function crearEstrategia(contenido) {
  switch (contenido.categoria) {
    case 'libro': return new PorPaginas(contenido.total)
    case 'pelicula': return new PorMinutos(contenido.total)
    case 'videojuego': return new PorPorcentaje()
    default: throw new Error(`Categoría desconocida: ${contenido.categoria}`)
  }
}

// Reglas de estado: el primer avance lo pasa a "en progreso" y el 100 % a "terminado".
export function estadoSegunAvance(porcentaje, valor) {
  if (porcentaje >= 100) return 'terminado'
  if (Number(valor) > 0) return 'en_progreso'
  return 'pendiente'
}

export function resumenAvance(contenido) {
  const e = crearEstrategia(contenido)
  const valor = contenido.valor || 0
  const porcentaje = e.porcentaje(valor)
  return { porcentaje, etiqueta: contenido.categoria === 'videojuego' ? e.etiqueta(valor) : `${e.etiqueta(valor)} · ${porcentaje} %`, unidad: e.unidad(), tope: e.tope() }
}
