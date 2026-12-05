// Registro de peticiones compartido por la API real y la simulada (consola de la demo).
const log = []
const subs = new Set()
export const apiLog = { all: () => log, subscribe: (f) => { subs.add(f); return () => subs.delete(f) } }

export function registrar(method, ruta, status, t0) {
  log.unshift({ method, ruta: `/api${ruta}`, status, ms: Math.round(performance.now() - t0), t: new Date() })
  if (log.length > 40) log.pop()
  subs.forEach((f) => f())
}

export class ApiError extends Error {
  constructor(status, data) { super(typeof data === 'string' ? data : 'Error'); this.status = status; this.data = data }
}
