// Cliente de la API REST real (Django REST framework en Render).
import { ApiError, registrar } from './registro.js'

const BASE = String(import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
const K = { access: 'bp_access', refresh: 'bp_refresh', user: 'bp_user' }
const get = (k) => { try { return localStorage.getItem(k) } catch { return null } }
const set = (k, v) => { try { localStorage.setItem(k, v) } catch { /* nada */ } }
const limpiar = () => Object.values(K).forEach((k) => { try { localStorage.removeItem(k) } catch { /* nada */ } })

export const DEMO = { nombre: 'Laura Martínez', correo: 'laura.martinez@correo.com', contrasena: 'biblioteca123' }

function normalizar(data) {
  if (!data) return 'Algo salió mal. Intenta de nuevo.'
  if (typeof data.detail === 'string') return data.detail
  if (typeof data === 'object') return Object.fromEntries(Object.entries(data).map(([k, v]) => [k, Array.isArray(v) ? String(v[0]) : String(v)]))
  return String(data)
}

async function call(method, ruta, body, { auth = true, retry = true } = {}) {
  const t0 = performance.now()
  const headers = { 'Content-Type': 'application/json' }
  if (auth && get(K.access)) headers.Authorization = `Bearer ${get(K.access)}`
  let res
  try {
    res = await fetch(BASE + ruta, { method, headers, body: body ? JSON.stringify(body) : undefined })
  } catch {
    registrar(method, ruta, 0, t0)
    throw new ApiError(0, 'No se pudo conectar con el servidor. Si estaba dormido, espera un minuto e intenta de nuevo.')
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null)
  registrar(method, ruta, res.status, t0)
  if (res.status === 401 && auth && retry && get(K.refresh)) {
    try {
      const r = await call('POST', '/auth/token/refresh/', { refresh: get(K.refresh) }, { auth: false, retry: false })
      set(K.access, r.access)
    } catch { limpiar(); throw new ApiError(401, 'Tu sesión venció.') }
    return call(method, ruta, body, { auth, retry: false })
  }
  if (!res.ok) throw new ApiError(res.status, normalizar(data))
  return data
}

function guardarSesion(r) {
  set(K.access, r.access); set(K.refresh, r.refresh); set(K.user, JSON.stringify(r.usuario))
  return r
}

const cuerpo = (d) => ({
  categoria: d.categoria, titulo: d.titulo, creador: d.creador || '', genero: d.genero || '', plataforma: d.plataforma || '',
  anio: d.anio === '' || d.anio == null ? null : Number(d.anio),
  total: d.categoria === 'videojuego' || d.total === '' || d.total == null ? null : Number(d.total),
})

export async function estadoServidor() {
  try { const r = await fetch(BASE + '/'); return await r.json() } catch { return null }
}

export function sesion() { try { return get(K.refresh) ? JSON.parse(get(K.user)) : null } catch { return null } }
export function cerrarSesion() { limpiar() }
export function reiniciarDemo() { limpiar() }

export const auth = {
  registro: async (d) => guardarSesion(await call('POST', '/auth/registro/', d, { auth: false })),
  login: async (d) => guardarSesion(await call('POST', '/auth/login/', d, { auth: false })),
}

export const contenidos = {
  listar: (f = {}) => {
    const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString()
    return call('GET', `/contenidos/${qs ? '?' + qs : ''}`)
  },
  obtener: (id) => call('GET', `/contenidos/${id}/`),
  crear: (d) => call('POST', '/contenidos/', cuerpo(d)),
  editar: (id, d) => call('PUT', `/contenidos/${id}/`, cuerpo(d)),
  eliminar: (id) => call('DELETE', `/contenidos/${id}/`),
  cambiarEstado: (id, estado) => call('PATCH', `/contenidos/${id}/estado/`, { estado }),
  registrarProgreso: (id, valor) => call('PUT', `/contenidos/${id}/progreso/`, { valor: Number(valor) }),
  guardarValoracion: (id, v) => call('PUT', `/contenidos/${id}/valoracion/`, v),
  eliminarValoracion: (id) => call('DELETE', `/contenidos/${id}/valoracion/`),
}
