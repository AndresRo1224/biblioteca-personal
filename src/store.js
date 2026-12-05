// Datos de demostración guardados en el navegador (localStorage).
// En la versión final estas funciones llaman a la API REST en Django.

const USERS = 'bp_users'
const SESSION = 'bp_session'
const itemsKey = (correo) => `bp_items_${correo}`

export const DEMO = { nombre: 'Laura Martínez', correo: 'laura.martinez@correo.com', contrasena: 'biblioteca123' }

const SEED = [
  { categoria: 'libro', titulo: 'Cien años de soledad', creador: 'Gabriel García Márquez', anio: 1967, genero: 'Novela', total: 300, valor: 120 },
  { categoria: 'pelicula', titulo: 'Interestelar', creador: 'Christopher Nolan', anio: 2014, genero: 'Ciencia ficción', total: 169, valor: 169, calificacion: 5, resena: 'La banda sonora y la escena del muelle son lo mejor.' },
  { categoria: 'videojuego', titulo: 'Minecraft', creador: 'Mojang Studios', anio: 2011, genero: 'Mundo abierto', plataforma: 'PC', valor: 60, calificacion: 4 },
  { categoria: 'libro', titulo: 'El principito', creador: 'Antoine de Saint-Exupéry', anio: 1943, genero: 'Fábula', total: 96, valor: 96, calificacion: 5 },
  { categoria: 'pelicula', titulo: 'Coco', creador: 'Lee Unkrich', anio: 2017, genero: 'Animación', total: 105, valor: 0 },
  { categoria: 'videojuego', titulo: 'Hollow Knight', creador: 'Team Cherry', anio: 2017, genero: 'Metroidvania', plataforma: 'Nintendo Switch', valor: 0 },
]

const read = (k, d) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d } catch { return d } }
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* sin almacenamiento */ } }
const uid = () => Math.random().toString(16).slice(2, 12)

export function porcentaje(item) {
  if (item.categoria === 'videojuego') return Math.max(0, Math.min(100, Math.round(item.valor || 0)))
  if (!item.total) return 0
  return Math.max(0, Math.min(100, Math.round(((item.valor || 0) / item.total) * 100)))
}

export function estadoPorAvance(item) {
  const p = porcentaje(item)
  if (p >= 100) return 'terminado'
  if ((item.valor || 0) > 0) return 'en_progreso'
  return 'pendiente'
}

function nuevoItem(datos) {
  const item = { id: uid(), calificacion: 0, resena: '', valor: 0, ...datos }
  item.estado = datos.estado || estadoPorAvance(item)
  return item
}

function seedUsers() {
  const users = read(USERS, null)
  if (!users) {
    write(USERS, [DEMO])
    write(itemsKey(DEMO.correo), SEED.map(nuevoItem))
  }
}

export function registrar({ nombre, correo, contrasena }) {
  seedUsers()
  const users = read(USERS, [])
  if (!nombre.trim()) return { error: { nombre: 'Escribe tu nombre.' } }
  if (!/^\S+@\S+\.\S+$/.test(correo)) return { error: { correo: 'Escribe un correo válido.' } }
  if (users.some((u) => u.correo.toLowerCase() === correo.toLowerCase())) return { error: { correo: 'Este correo ya está registrado.' } }
  if (contrasena.length < 8) return { error: { contrasena: 'La contraseña debe tener al menos 8 caracteres.' } }
  const user = { nombre: nombre.trim(), correo: correo.trim(), contrasena }
  write(USERS, [...users, user])
  write(itemsKey(user.correo), [])
  write(SESSION, { nombre: user.nombre, correo: user.correo })
  return { user: { nombre: user.nombre, correo: user.correo } }
}

export function iniciarSesion(correo, contrasena) {
  seedUsers()
  const u = read(USERS, []).find((x) => x.correo.toLowerCase() === correo.trim().toLowerCase() && x.contrasena === contrasena)
  if (!u) return { error: 'Correo o contraseña incorrectos.' }
  const user = { nombre: u.nombre, correo: u.correo }
  write(SESSION, user)
  return { user }
}

export const sesionActual = () => { seedUsers(); return read(SESSION, null) }
export const cerrarSesion = () => { try { localStorage.removeItem(SESSION) } catch { /* nada */ } }

export const listar = (correo) => read(itemsKey(correo), [])
const guardarTodos = (correo, items) => write(itemsKey(correo), items)

export function crear(correo, datos) {
  const item = nuevoItem({ ...datos, valor: 0, estado: 'pendiente' })
  guardarTodos(correo, [item, ...listar(correo)])
  return item
}

export function actualizar(correo, id, cambios) {
  const items = listar(correo).map((i) => (i.id === id ? { ...i, ...cambios } : i))
  guardarTodos(correo, items)
  return items.find((i) => i.id === id)
}

export function registrarAvance(correo, id, valor) {
  const item = listar(correo).find((i) => i.id === id)
  const tope = item.categoria === 'videojuego' ? 100 : item.total || 0
  const v = Math.max(0, Math.min(tope, Number(valor) || 0))
  const nuevo = { ...item, valor: v }
  return actualizar(correo, id, { valor: v, estado: estadoPorAvance(nuevo) })
}

export function eliminar(correo, id) {
  guardarTodos(correo, listar(correo).filter((i) => i.id !== id))
}

export function reiniciarDemo() {
  try { Object.keys(localStorage).filter((k) => k.startsWith('bp_')).forEach((k) => localStorage.removeItem(k)) } catch { /* nada */ }
  seedUsers()
}
