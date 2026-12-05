// Cliente de la API REST (Django REST framework). Todas las peticiones pasan por aquí:
// agrega el token, lo renueva cuando vence y traduce el JSON de la API al que usan las vistas.
import { ApiError, registrar } from './registro.js'

const BASE = String(import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api').replace(/\/$/, '')
const ESPERA_MAXIMA = 60000 // el servidor gratuito puede tardar cerca de un minuto en despertar
const K = { access: 'bp_access', refresh: 'bp_refresh', user: 'bp_user' }
const get = (k) => { try { return localStorage.getItem(k) } catch { return null } }
const set = (k, v) => { try { localStorage.setItem(k, v) } catch { /* sin almacenamiento */ } }
const limpiar = () => Object.values(K).forEach((k) => { try { localStorage.removeItem(k) } catch { /* nada */ } })

function normalizar(data) {
  if (!data) return 'Algo salió mal. Intenta de nuevo.'
  if (typeof data.detail === 'string') return data.detail
  if (typeof data === 'object') return Object.fromEntries(Object.entries(data).map(([k, v]) => [k, Array.isArray(v) ? String(v[0]) : String(v)]))
  return String(data)
}

async function call(method, ruta, body, { auth = true, retry = true, signal } = {}) {
  const t0 = performance.now()
  const headers = { 'Content-Type': 'application/json' }
  if (auth && get(K.access)) headers.Authorization = `Bearer ${get(K.access)}`
  const control = new AbortController()
  const reloj = setTimeout(() => control.abort(), ESPERA_MAXIMA)
  // Quien llama puede cancelar la petición (por ejemplo, el buscador cuando el usuario sigue escribiendo).
  if (signal) signal.addEventListener('abort', () => control.abort(), { once: true })
  let res
  try {
    res = await fetch(BASE + ruta, { method, headers, body: body ? JSON.stringify(body) : undefined, signal: control.signal })
  } catch (e) {
    if (signal?.aborted) throw e
    registrar(method, ruta, 0, t0)
    throw new ApiError(0, e.name === 'AbortError'
      ? 'El servidor tardó demasiado en responder. Intenta de nuevo.'
      : 'No se pudo conectar con el servidor. Revisa tu conexión e intenta de nuevo.')
  } finally { clearTimeout(reloj) }
  const data = res.status === 204 ? null : await res.json().catch(() => null)
  registrar(method, ruta, res.status, t0)
  if (res.status === 401 && auth && retry && get(K.refresh)) {
    try {
      const r = await call('POST', '/auth/token/refresh/', { refresh: get(K.refresh) }, { auth: false, retry: false })
      set(K.access, r.access)
    } catch { limpiar(); throw new ApiError(401, 'Tu sesión venció. Vuelve a iniciar sesión.') }
    return call(method, ruta, body, { auth, retry: false, signal })
  }
  if (!res.ok) throw new ApiError(res.status, normalizar(data))
  return data
}

/* ---------- adaptación del JSON ---------- */
export function desdeApi(c) {
  return {
    id: c.id, categoria: c.categoria, titulo: c.titulo, creador: c.creador || '', anio: c.anio ?? '', genero: c.genero || '',
    plataforma: c.plataforma || '', total: c.progreso?.total ?? c.total_paginas ?? c.duracion_minutos ?? 100,
    valor: c.progreso?.valor_actual ?? 0, porcentaje: c.progreso?.porcentaje ?? 0, estado: c.estado,
    calificacion: c.valoracion?.calificacion ?? 0, resena: c.valoracion?.resena ?? '',
    creado: Date.parse(c.fecha_creacion) || 0,
  }
}

export function haciaApi(d) {
  const cuerpo = {
    categoria: d.categoria, titulo: d.titulo, creador: d.creador || '', genero: d.genero || '',
    anio: d.anio === '' || d.anio == null ? null : Number(d.anio),
  }
  const total = d.total === '' || d.total == null ? null : Number(d.total)
  if (d.categoria === 'libro') cuerpo.total_paginas = total
  if (d.categoria === 'pelicula') cuerpo.duracion_minutos = total
  if (d.categoria === 'videojuego') cuerpo.plataforma = d.plataforma || ''
  return cuerpo
}

// Los errores de la API usan el nombre de campo del backend; la vista usa "total".
const errorCampos = (e) => {
  if (e instanceof ApiError && e.data && typeof e.data === 'object') {
    const { total_paginas: tp, duracion_minutos: dm, ...resto } = e.data
    if (tp || dm) e.data = { ...resto, total: tp || dm }
  }
  throw e
}

/* ---------- sesión ---------- */
function guardarSesion(r) {
  set(K.access, r.access); set(K.refresh, r.refresh); set(K.user, JSON.stringify(r.usuario))
  return r
}
export function sesion() { try { return get(K.refresh) ? JSON.parse(get(K.user)) : null } catch { return null } }
export function cerrarSesion() { limpiar() }

/* ---------- endpoints (Tabla 12 del manual técnico) ---------- */
export const auth = {
  registro: async (d) => guardarSesion(await call('POST', '/auth/registro/', d, { auth: false })),
  login: async (d) => guardarSesion(await call('POST', '/auth/login/', d, { auth: false })),
}

export const contenidos = {
  listar: async (f = {}) => {
    const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString()
    return (await call('GET', `/contenidos/${qs ? '?' + qs : ''}`)).map(desdeApi)
  },
  obtener: async (id) => desdeApi(await call('GET', `/contenidos/${id}/`)),
  crear: async (d) => desdeApi(await call('POST', '/contenidos/', haciaApi(d)).catch(errorCampos)),
  editar: async (id, d) => desdeApi(await call('PUT', `/contenidos/${id}/`, haciaApi(d)).catch(errorCampos)),
  eliminar: (id) => call('DELETE', `/contenidos/${id}/`),
  cambiarEstado: async (id, estado) => desdeApi(await call('PATCH', `/contenidos/${id}/estado/`, { estado })),
  registrarProgreso: async (id, valor) => desdeApi(await call('PUT', `/contenidos/${id}/progreso/`, { valor: Number(valor) })),
  guardarValoracion: async (id, v) => desdeApi(await call('PUT', `/contenidos/${id}/valoracion/`, v)),
  eliminarValoracion: (id) => call('DELETE', `/contenidos/${id}/valoracion/`),
}

// Catálogos externos: sugerencias de títulos para el formulario de un contenido nuevo.
export const catalogo = {
  buscar: async (categoria, q, signal) => {
    const qs = new URLSearchParams({ categoria, q }).toString()
    return (await call('GET', `/catalogo/buscar/?${qs}`, null, { signal })).resultados
  },
}

export { apiLog, ApiError } from './registro.js'
