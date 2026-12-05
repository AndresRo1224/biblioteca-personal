// API REST simulada. Usa las mismas rutas y códigos de respuesta del manual técnico
// (Tablas 12 y 13), pero guarda los datos en el navegador (localStorage).
// Para conectar el backend real en Django, basta con cambiar `request` por un fetch
// a import.meta.env.VITE_API_URL.

import { crearEstrategia, estadoSegunAvance } from '../domain/progreso.js'

const LATENCIA = 180
const K = { users: 'bp_users', token: 'bp_token', items: (c) => `bp_items_${c}` }

export const DEMO = { nombre: 'Laura Martínez', correo: 'laura.martinez@correo.com', contrasena: 'biblioteca123' }

const SEED = [
  { categoria: 'libro', titulo: 'Cien años de soledad', creador: 'Gabriel García Márquez', anio: 1967, genero: 'Novela', total: 300, valor: 120, calificacion: 0 },
  { categoria: 'pelicula', titulo: 'Interestelar', creador: 'Christopher Nolan', anio: 2014, genero: 'Ciencia ficción', total: 169, valor: 169, calificacion: 5, resena: 'La banda sonora y la escena del muelle son lo mejor.' },
  { categoria: 'videojuego', titulo: 'Minecraft', creador: 'Mojang Studios', anio: 2011, genero: 'Mundo abierto', plataforma: 'PC', valor: 60, calificacion: 4 },
  { categoria: 'libro', titulo: 'El principito', creador: 'Antoine de Saint-Exupéry', anio: 1943, genero: 'Fábula', total: 96, valor: 96, calificacion: 5, resena: 'Corto, pero para releer cada cierto tiempo.' },
  { categoria: 'pelicula', titulo: 'Coco', creador: 'Lee Unkrich', anio: 2017, genero: 'Animación', total: 105, valor: 0 },
  { categoria: 'videojuego', titulo: 'Hollow Knight', creador: 'Team Cherry', anio: 2017, genero: 'Metroidvania', plataforma: 'Nintendo Switch', valor: 0 },
  { categoria: 'libro', titulo: 'Rayuela', creador: 'Julio Cortázar', anio: 1963, genero: 'Novela', total: 600, valor: 45 },
  { categoria: 'pelicula', titulo: 'El viaje de Chihiro', creador: 'Hayao Miyazaki', anio: 2001, genero: 'Animación', total: 125, valor: 125, calificacion: 4 },
]

/* ---------- almacenamiento ---------- */
const read = (k, d) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d } catch { return d } }
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* sin almacenamiento */ } }
const del = (k) => { try { localStorage.removeItem(k) } catch { /* nada */ } }
const uid = () => Array.from({ length: 10 }, () => Math.floor(Math.random() * 16).toString(16)).join('')

function conAvance(item) {
  const e = crearEstrategia(item)
  const porcentaje = e.porcentaje(item.valor || 0)
  return { ...item, porcentaje }
}

function nuevo(datos, i = 0) {
  const base = { id: uid(), calificacion: 0, resena: '', valor: 0, creado: Date.now() - i * 3600e3, ...datos }
  const c = conAvance(base)
  return { ...c, estado: datos.estado || estadoSegunAvance(c.porcentaje, c.valor) }
}

function sembrar() {
  if (read(K.users, null)) return
  write(K.users, [DEMO])
  write(K.items(DEMO.correo), SEED.map(nuevo))
}

/* ---------- registro de peticiones (para la consola de la demo) ---------- */
const log = []
const subs = new Set()
export const apiLog = { all: () => log, subscribe: (f) => { subs.add(f); return () => subs.delete(f) } }

export class ApiError extends Error {
  constructor(status, data) { super(typeof data === 'string' ? data : 'Error'); this.status = status; this.data = data }
}

async function request(method, ruta, handler) {
  const t0 = performance.now()
  await new Promise((r) => setTimeout(r, LATENCIA + Math.random() * 120))
  let status = 200, data = null
  try { [status, data] = handler() } catch (e) { status = e.status || 500; data = e.data || e.message }
  log.unshift({ method, ruta: `/api${ruta}`, status, ms: Math.round(performance.now() - t0), t: new Date() })
  if (log.length > 40) log.pop()
  subs.forEach((f) => f())
  if (status >= 400) throw new ApiError(status, data)
  return data
}

/* ---------- token (simula JWT con vencimiento) ---------- */
const DIA = 24 * 3600e3
function emitirToken(usuario) {
  const token = btoa(JSON.stringify({ sub: usuario.correo, nombre: usuario.nombre, exp: Date.now() + DIA }))
  write(K.token, token)
  return token
}
function usuarioDelToken() {
  const t = read(K.token, null)
  if (!t) throw new ApiError(401, 'Falta el token o ya venció.')
  try {
    const p = JSON.parse(atob(t))
    if (p.exp < Date.now()) throw new Error()
    return p
  } catch { del(K.token); throw new ApiError(401, 'Falta el token o ya venció.') }
}
export function sesion() { sembrar(); try { const p = usuarioDelToken(); return { nombre: p.nombre, correo: p.sub } } catch { return null } }
export function cerrarSesion() { del(K.token) }
export function reiniciarDemo() {
  try { Object.keys(localStorage).filter((k) => k.startsWith('bp_')).forEach((k) => localStorage.removeItem(k)) } catch { /* nada */ }
  sembrar()
}

/* ---------- validaciones del servidor ---------- */
function validarContenido(d) {
  const err = {}
  if (!['libro', 'pelicula', 'videojuego'].includes(d.categoria)) err.categoria = 'Elige una categoría.'
  if (!String(d.titulo || '').trim()) err.titulo = 'El título es obligatorio.'
  if (d.categoria === 'libro' && !(Number(d.total) > 0)) err.total = 'Escribe el total de páginas.'
  if (d.categoria === 'pelicula' && !(Number(d.total) > 0)) err.total = 'Escribe la duración en minutos.'
  if (d.anio && (Number(d.anio) < 1800 || Number(d.anio) > 2100)) err.anio = 'Revisa el año.'
  if (Object.keys(err).length) throw new ApiError(400, err)
}
const limpiar = (d) => ({
  categoria: d.categoria, titulo: String(d.titulo).trim(), creador: String(d.creador || '').trim(), anio: d.anio ? Number(d.anio) : '',
  genero: String(d.genero || '').trim(), plataforma: String(d.plataforma || '').trim(), total: d.categoria === 'videojuego' ? 100 : Number(d.total),
})

/* ---------- endpoints ---------- */
export const auth = {
  registro: (d) => request('POST', '/auth/registro/', () => {
    sembrar()
    const users = read(K.users, [])
    const err = {}
    if (!String(d.nombre || '').trim()) err.nombre = 'Escribe tu nombre.'
    if (!/^\S+@\S+\.\S+$/.test(d.correo || '')) err.correo = 'Escribe un correo válido.'
    else if (users.some((u) => u.correo.toLowerCase() === d.correo.toLowerCase())) err.correo = 'Este correo ya está registrado.'
    if (String(d.contrasena || '').length < 8) err.contrasena = 'La contraseña debe tener al menos 8 caracteres.'
    if (Object.keys(err).length) throw new ApiError(400, err)
    const u = { nombre: d.nombre.trim(), correo: d.correo.trim(), contrasena: d.contrasena }
    write(K.users, [...users, u]); write(K.items(u.correo), [])
    return [201, { access: emitirToken(u), usuario: { nombre: u.nombre, correo: u.correo } }]
  }),
  login: (d) => request('POST', '/auth/login/', () => {
    sembrar()
    const u = read(K.users, []).find((x) => x.correo.toLowerCase() === String(d.correo).trim().toLowerCase() && x.contrasena === d.contrasena)
    if (!u) throw new ApiError(400, 'Correo o contraseña incorrectos.')
    return [200, { access: emitirToken(u), usuario: { nombre: u.nombre, correo: u.correo } }]
  }),
}

const mios = () => { const u = usuarioDelToken(); return { correo: u.sub, items: read(K.items(u.sub), []) } }
function buscar(id) {
  const { correo, items } = mios()
  const item = items.find((i) => i.id === id)
  // Si no existe o es de otro usuario, la respuesta es la misma: 404 (RNF-05).
  if (!item) throw new ApiError(404, 'El contenido no existe o pertenece a otro usuario.')
  return { correo, items, item }
}
function guardar(correo, items, item) {
  write(K.items(correo), items.map((i) => (i.id === item.id ? item : i)))
  return item
}

export const contenidos = {
  listar: (f = {}) => request('GET', `/contenidos/${f.q || f.categoria || f.estado ? '?' + new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString() : ''}`, () => {
    const { items } = mios()
    const q = (f.q || '').trim().toLowerCase()
    return [200, items.filter((i) => (!f.categoria || i.categoria === f.categoria) && (!f.estado || i.estado === f.estado) && (!q || i.titulo.toLowerCase().includes(q)))]
  }),
  obtener: (id) => request('GET', `/contenidos/${id}/`, () => [200, buscar(id).item]),
  crear: (d) => request('POST', '/contenidos/', () => {
    const { correo, items } = mios()
    validarContenido(d)
    const item = nuevo({ ...limpiar(d), valor: 0, estado: 'pendiente', creado: Date.now() })
    write(K.items(correo), [item, ...items])
    return [201, item]
  }),
  editar: (id, d) => request('PUT', `/contenidos/${id}/`, () => {
    const { correo, items, item } = buscar(id)
    validarContenido({ ...d, categoria: item.categoria })
    const datos = limpiar({ ...d, categoria: item.categoria })
    const valor = Math.min(item.valor || 0, datos.total)
    const c = conAvance({ ...item, ...datos, valor })
    return [200, guardar(correo, items, { ...c, estado: item.estado === 'pendiente' && valor === 0 ? 'pendiente' : estadoSegunAvance(c.porcentaje, valor) })]
  }),
  eliminar: (id) => request('DELETE', `/contenidos/${id}/`, () => {
    const { correo, items } = buscar(id)
    write(K.items(correo), items.filter((i) => i.id !== id))
    return [204, null]
  }),
  cambiarEstado: (id, estado) => request('PATCH', `/contenidos/${id}/estado/`, () => {
    if (!['pendiente', 'en_progreso', 'terminado'].includes(estado)) throw new ApiError(400, 'Estado no válido.')
    const { correo, items, item } = buscar(id)
    return [200, guardar(correo, items, { ...item, estado })]
  }),
  registrarProgreso: (id, valor) => request('PUT', `/contenidos/${id}/progreso/`, () => {
    const { correo, items, item } = buscar(id)
    const e = crearEstrategia(item)
    const v = Number(valor)
    if (!Number.isFinite(v) || v < 0 || v > e.tope()) throw new ApiError(400, `El valor debe estar entre 0 y ${e.tope()}.`)
    const porcentaje = e.porcentaje(v)
    return [200, guardar(correo, items, { ...item, valor: v, porcentaje, estado: estadoSegunAvance(porcentaje, v) })]
  }),
  guardarValoracion: (id, { calificacion, resena }) => request('PUT', `/contenidos/${id}/valoracion/`, () => {
    if (!Number.isInteger(calificacion) || calificacion < 1 || calificacion > 5) throw new ApiError(400, 'La calificación debe estar entre 1 y 5.')
    if (String(resena || '').length > 500) throw new ApiError(400, 'La reseña no puede superar los 500 caracteres.')
    const { correo, items, item } = buscar(id)
    return [200, guardar(correo, items, { ...item, calificacion, resena: String(resena || '').trim() })]
  }),
  eliminarValoracion: (id) => request('DELETE', `/contenidos/${id}/valoracion/`, () => {
    const { correo, items, item } = buscar(id)
    guardar(correo, items, { ...item, calificacion: 0, resena: '' })
    return [204, null]
  }),
}
