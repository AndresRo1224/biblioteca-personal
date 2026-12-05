import { useEffect, useMemo, useState } from 'react'
import * as api from './store.js'

const CATS = { libro: 'Libro', pelicula: 'Película', videojuego: 'Videojuego' }
const CATS_PL = { todos: 'Todos', libro: 'Libros', pelicula: 'Películas', videojuego: 'Videojuegos' }
const ESTADOS = { pendiente: 'Pendiente', en_progreso: 'En progreso', terminado: 'Terminado' }

function detalleAvance(i) {
  const p = api.porcentaje(i)
  if (i.categoria === 'libro') return `Página ${i.valor || 0} de ${i.total} · ${p} %`
  if (i.categoria === 'pelicula') return `Minuto ${i.valor || 0} de ${i.total} · ${p} %`
  return `${p} % completado`
}

function Stars({ value, onChange, size = 18 }) {
  return (
    <span className="stars" aria-label={`Calificación: ${value || 0} de 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <button key={n} type="button" className={n <= value ? 'star on' : 'star'} style={{ fontSize: size }}
          onClick={onChange ? () => onChange(n) : undefined} disabled={!onChange} aria-label={`${n} estrellas`}>★</button>
      ))}
    </span>
  )
}

function Logo() {
  return (
    <span className="logo" aria-hidden="true">
      <i style={{ height: 14, background: 'var(--amber)' }} /><i style={{ height: 20, background: 'var(--paper)' }} /><i style={{ height: 11, background: '#5B6FA8' }} />
    </span>
  )
}

/* ---------- Acceso ---------- */
function Login({ go, onLogin }) {
  const [correo, setCorreo] = useState(api.DEMO.correo)
  const [contrasena, setContrasena] = useState(api.DEMO.contrasena)
  const [error, setError] = useState('')
  const submit = (e) => {
    e.preventDefault()
    const r = api.iniciarSesion(correo, contrasena)
    if (r.error) setError(r.error); else onLogin(r.user)
  }
  return (
    <AuthLayout>
      <form className="panel" onSubmit={submit}>
        <h2>Iniciar sesión</h2>
        <p className="muted">Entra a tu biblioteca personal.</p>
        <label>Correo electrónico<input type="email" value={correo} onChange={(e) => setCorreo(e.target.value)} required /></label>
        <label>Contraseña<input type="password" value={contrasena} onChange={(e) => setContrasena(e.target.value)} required /></label>
        {error && <p className="err">⚠ {error}</p>}
        <button className="btn primary full">Iniciar sesión</button>
        <p className="muted center">¿No tienes cuenta? <a href="#" onClick={(e) => { e.preventDefault(); go('registro') }}>Regístrate</a></p>
        <p className="hint">Cuenta de prueba ya escrita: {api.DEMO.correo} / {api.DEMO.contrasena}</p>
      </form>
    </AuthLayout>
  )
}

function Registro({ go, onLogin }) {
  const [f, setF] = useState({ nombre: '', correo: '', contrasena: '' })
  const [err, setErr] = useState({})
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = (e) => {
    e.preventDefault()
    const r = api.registrar(f)
    if (r.error) setErr(r.error); else onLogin(r.user)
  }
  return (
    <AuthLayout>
      <form className="panel" onSubmit={submit} noValidate>
        <h2>Crear cuenta</h2>
        <p className="muted">Solo toma un minuto.</p>
        <label>Nombre<input className={err.nombre ? 'bad' : ''} value={f.nombre} onChange={set('nombre')} />{err.nombre && <span className="err">⚠ {err.nombre}</span>}</label>
        <label>Correo electrónico<input className={err.correo ? 'bad' : ''} type="email" value={f.correo} onChange={set('correo')} />{err.correo && <span className="err">⚠ {err.correo}</span>}</label>
        <label>Contraseña (mínimo 8 caracteres)<input className={err.contrasena ? 'bad' : ''} type="password" value={f.contrasena} onChange={set('contrasena')} />{err.contrasena && <span className="err">⚠ {err.contrasena}</span>}</label>
        <button className="btn primary full">Crear cuenta</button>
        <p className="muted center">¿Ya tienes cuenta? <a href="#" onClick={(e) => { e.preventDefault(); go('login') }}>Inicia sesión</a></p>
      </form>
    </AuthLayout>
  )
}

function AuthLayout({ children }) {
  return (
    <div className="auth">
      <div className="auth-hero">
        <div className="brand"><Logo /> Biblioteca personal</div>
        <h1>Tus videojuegos, libros y películas en un solo lugar.</h1>
        <p>Registra lo que juegas, lees o ves, sigue tu avance y califícalo con una reseña corta.</p>
        <div className="shelf"><i /><i /><i /></div>
      </div>
      <div className="auth-form">{children}</div>
    </div>
  )
}

/* ---------- Biblioteca ---------- */
function Header({ user, onLogout, onHome }) {
  return (
    <header className="top">
      <button className="brand linklike" onClick={onHome}><Logo /> Biblioteca personal</button>
      <div className="top-right">
        <span className="user">{user.nombre}</span>
        <button className="btn ghost small" onClick={onLogout}>Cerrar sesión</button>
      </div>
    </header>
  )
}

function Biblioteca({ items, open, add }) {
  const [cat, setCat] = useState('todos')
  const [estado, setEstado] = useState('todos')
  const [q, setQ] = useState('')
  const lista = useMemo(() => items.filter((i) =>
    (cat === 'todos' || i.categoria === cat) &&
    (estado === 'todos' || i.estado === estado) &&
    i.titulo.toLowerCase().includes(q.trim().toLowerCase())), [items, cat, estado, q])
  const cuenta = (e) => items.filter((i) => i.estado === e).length
  return (
    <div className="lib">
      <aside className="side">
        <p className="side-t">Categoría</p>
        {Object.entries(CATS_PL).map(([k, v]) => (
          <button key={k} className={cat === k ? 'side-i on' : 'side-i'} onClick={() => setCat(k)}>
            {v}<span>{k === 'todos' ? items.length : items.filter((i) => i.categoria === k).length}</span>
          </button>
        ))}
        <p className="side-t">Estado</p>
        {['todos', 'pendiente', 'en_progreso', 'terminado'].map((k) => (
          <button key={k} className={estado === k ? 'side-i on' : 'side-i'} onClick={() => setEstado(k)}>
            {k === 'todos' ? 'Todos' : ESTADOS[k]}<span>{k === 'todos' ? items.length : cuenta(k)}</span>
          </button>
        ))}
      </aside>
      <section className="main">
        <div className="main-head">
          <div>
            <h1>Mi biblioteca</h1>
            <p className="muted">{items.length} contenidos · {cuenta('en_progreso')} en progreso · {cuenta('terminado')} terminados</p>
          </div>
          <button className="btn primary" onClick={add}>+ Agregar contenido</button>
        </div>
        <input className="search" placeholder="Buscar por título…" value={q} onChange={(e) => setQ(e.target.value)} />
        <div className="chips mobile-only">
          {Object.entries(CATS_PL).map(([k, v]) => <button key={k} className={cat === k ? 'chip on' : 'chip'} onClick={() => setCat(k)}>{v}</button>)}
          <select value={estado} onChange={(e) => setEstado(e.target.value)}>
            <option value="todos">Estado: todos</option>
            {Object.entries(ESTADOS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
        {lista.length === 0 ? (
          <div className="empty">
            <p><b>{items.length === 0 ? 'Tu biblioteca está vacía.' : 'No hay contenidos con esos filtros.'}</b></p>
            <p className="muted">{items.length === 0 ? 'Agrega tu primer videojuego, libro o película.' : 'Quita los filtros o revisa lo que escribiste en el buscador.'}</p>
          </div>
        ) : (
          <div className="grid">
            {lista.map((i) => (
              <button key={i.id} className="card" onClick={() => open(i.id)}>
                <div className={`cover c-${i.categoria}`}><span>{CATS[i.categoria]}</span></div>
                <div className="card-b">
                  <div className="row"><span className={`badge b-${i.estado}`}>{ESTADOS[i.estado]}</span><Stars value={i.calificacion} size={14} /></div>
                  <h3>{i.titulo}</h3>
                  <p className="muted small">{[i.creador, i.anio].filter(Boolean).join(' · ')}</p>
                  <div className="bar"><i style={{ width: `${api.porcentaje(i)}%` }} /></div>
                  <p className="muted small">{detalleAvance(i)}</p>
                </div>
              </button>
            ))}
          </div>
        )}
      </section>
      <button className="fab mobile-only" onClick={add}>+ Agregar</button>
    </div>
  )
}

/* ---------- Formulario ---------- */
function Formulario({ inicial, onSave, onCancel }) {
  const editando = Boolean(inicial)
  const [f, setF] = useState(inicial || { categoria: 'libro', titulo: '', creador: '', anio: '', genero: '', total: '', plataforma: '' })
  const [err, setErr] = useState('')
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = (e) => {
    e.preventDefault()
    if (!f.titulo.trim()) return setErr('El título es obligatorio.')
    if (f.categoria !== 'videojuego' && !(Number(f.total) > 0)) return setErr(f.categoria === 'libro' ? 'Escribe el total de páginas.' : 'Escribe la duración en minutos.')
    onSave({ ...f, titulo: f.titulo.trim(), anio: f.anio ? Number(f.anio) : '', total: f.categoria === 'videojuego' ? undefined : Number(f.total) })
  }
  return (
    <form className="panel wide" onSubmit={submit}>
      <h1>{editando ? 'Editar contenido' : 'Agregar contenido'}</h1>
      <p className="muted">{editando ? 'Cambia los datos y guarda.' : 'Se guardará como pendiente, con 0 % de avance.'}</p>
      <p className="lbl">Categoría</p>
      <div className="seg">
        {Object.entries(CATS).map(([k, v]) => (
          <button type="button" key={k} disabled={editando} className={f.categoria === k ? 'on' : ''} onClick={() => setF({ ...f, categoria: k })}>{v}</button>
        ))}
      </div>
      <label>Título *<input value={f.titulo} onChange={set('titulo')} /></label>
      <div className="cols">
        <label>{f.categoria === 'libro' ? 'Autor' : f.categoria === 'pelicula' ? 'Director' : 'Estudio'}<input value={f.creador} onChange={set('creador')} /></label>
        <label>Año<input type="number" value={f.anio} onChange={set('anio')} /></label>
      </div>
      <div className="cols">
        <label>Género<input value={f.genero} onChange={set('genero')} /></label>
        {f.categoria === 'libro' && <label>Total de páginas *<input type="number" min="1" value={f.total} onChange={set('total')} /></label>}
        {f.categoria === 'pelicula' && <label>Duración (minutos) *<input type="number" min="1" value={f.total} onChange={set('total')} /></label>}
        {f.categoria === 'videojuego' && <label>Plataforma<input value={f.plataforma} onChange={set('plataforma')} /></label>}
      </div>
      {err && <p className="err">⚠ {err}</p>}
      <div className="actions"><button type="button" className="btn ghost" onClick={onCancel}>Cancelar</button><button className="btn primary">Guardar</button></div>
    </form>
  )
}

/* ---------- Detalle ---------- */
function Detalle({ item, back, edit, onAvance, onEstado, onValoracion, onDelete }) {
  const [valor, setValor] = useState(item.valor || 0)
  const [cal, setCal] = useState(item.calificacion || 0)
  const [resena, setResena] = useState(item.resena || '')
  const [confirm, setConfirm] = useState(false)
  const [msg, setMsg] = useState('')
  useEffect(() => { setValor(item.valor || 0) }, [item.valor])
  const flash = (t) => { setMsg(t); setTimeout(() => setMsg(''), 2200) }
  const unidad = item.categoria === 'libro' ? `Página actual (de ${item.total})` : item.categoria === 'pelicula' ? `Minuto actual (de ${item.total})` : 'Porcentaje completado (0 a 100)'
  return (
    <div className="detail">
      <button className="linklike back" onClick={back}>← Volver a mi biblioteca</button>
      <div className="detail-g">
        <div className="panel">
          <div className={`cover big c-${item.categoria}`}><span>{CATS[item.categoria]}</span></div>
          <h1>{item.titulo}</h1>
          <p className="muted">{[item.creador, item.anio, item.genero, item.plataforma].filter(Boolean).join(' · ')}</p>
          <div className="actions left"><button className="btn ghost small" onClick={edit}>Editar</button><button className="btn danger small" onClick={() => setConfirm(true)}>Eliminar</button></div>
        </div>
        <div className="stack">
          <div className="panel">
            <h2>Estado y avance</h2>
            <div className="seg">
              {Object.entries(ESTADOS).map(([k, v]) => <button key={k} className={item.estado === k ? 'on' : ''} onClick={() => onEstado(k)}>{v}</button>)}
            </div>
            <label>{unidad}
              <div className="inline"><input type="number" min="0" value={valor} onChange={(e) => setValor(e.target.value)} />
                <button className="btn primary" onClick={() => { onAvance(valor); flash('Avance registrado.') }}>Registrar avance</button></div>
            </label>
            <div className="bar big"><i style={{ width: `${api.porcentaje(item)}%` }} /></div>
            <p className="muted small">{detalleAvance(item)} · el estado se actualiza solo</p>
          </div>
          <div className="panel">
            <h2>Calificación y reseña</h2>
            <Stars value={cal} onChange={setCal} size={30} />
            <label>Reseña (opcional)<textarea maxLength={500} rows={3} value={resena} onChange={(e) => setResena(e.target.value)} placeholder="¿Qué te pareció?" /></label>
            <p className="muted small right">{resena.length}/500</p>
            <div className="actions">
              <button className="btn ghost small" onClick={() => { setCal(0); setResena(''); onValoracion(0, ''); flash('Valoración eliminada.') }}>Eliminar valoración</button>
              <button className="btn primary" disabled={!cal} onClick={() => { onValoracion(cal, resena); flash('Valoración guardada.') }}>Guardar valoración</button>
            </div>
          </div>
          {msg && <p className="toast">✓ {msg}</p>}
        </div>
      </div>
      {confirm && (
        <div className="modal" onClick={() => setConfirm(false)}>
          <div className="panel" onClick={(e) => e.stopPropagation()}>
            <h2>¿Eliminar «{item.titulo}»?</h2>
            <p className="muted">También se borran su avance y su calificación. Esta acción no se puede deshacer.</p>
            <div className="actions"><button className="btn ghost" onClick={() => setConfirm(false)}>Cancelar</button><button className="btn danger" onClick={onDelete}>Eliminar</button></div>
          </div>
        </div>
      )}
    </div>
  )
}

/* ---------- App ---------- */
export default function App() {
  const [user, setUser] = useState(() => api.sesionActual())
  const [view, setView] = useState(user ? 'biblioteca' : 'login')
  const [items, setItems] = useState(() => (user ? api.listar(user.correo) : []))
  const [sel, setSel] = useState(null)
  const refresh = () => setItems(api.listar(user.correo))
  const go = (v) => { setView(v); window.scrollTo(0, 0) }
  const login = (u) => { setUser(u); setItems(api.listar(u.correo)); go('biblioteca') }
  const logout = () => { api.cerrarSesion(); setUser(null); go('login') }
  const item = items.find((i) => i.id === sel)

  let body
  if (!user) body = view === 'registro' ? <Registro go={go} onLogin={login} /> : <Login go={go} onLogin={login} />
  else if (view === 'nuevo') body = <Formulario onCancel={() => go('biblioteca')} onSave={(d) => { const n = api.crear(user.correo, d); refresh(); setSel(n.id); go('detalle') }} />
  else if (view === 'editar' && item) body = <Formulario inicial={item} onCancel={() => go('detalle')} onSave={(d) => { api.actualizar(user.correo, item.id, d); refresh(); go('detalle') }} />
  else if (view === 'detalle' && item) body = (
    <Detalle key={item.id} item={item} back={() => go('biblioteca')} edit={() => go('editar')}
      onAvance={(v) => { api.registrarAvance(user.correo, item.id, v); refresh() }}
      onEstado={(e) => { api.actualizar(user.correo, item.id, { estado: e }); refresh() }}
      onValoracion={(c, r) => { api.actualizar(user.correo, item.id, { calificacion: c, resena: r }); refresh() }}
      onDelete={() => { api.eliminar(user.correo, item.id); refresh(); go('biblioteca') }} />
  )
  else body = <Biblioteca items={items} open={(id) => { setSel(id); go('detalle') }} add={() => go('nuevo')} />

  return (
    <div className="app">
      <div className="demo">Prototipo de demostración: los datos se guardan en este navegador. La versión final usa la API en Django y MongoDB Atlas.
        <button className="linklike" onClick={() => { api.reiniciarDemo(); setUser(null); setItems([]); go('login') }}>Reiniciar demo</button></div>
      {user && <Header user={user} onLogout={logout} onHome={() => go('biblioteca')} />}
      <main className={user ? 'wrap' : ''}>{body}</main>
    </div>
  )
}
