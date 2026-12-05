import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { contenidos } from '../api/cliente.js'
import { Badge, Cover, Progreso, Skeleton, Stars } from '../componentes/ui.jsx'
import { useSesion } from '../sesion.jsx'
import { CATS_PL, ESTADOS } from '../utilidades/formato.js'

const ORDEN = {
  recientes: { t: 'Más recientes', f: (a, b) => b.creado - a.creado },
  titulo: { t: 'Título (A–Z)', f: (a, b) => a.titulo.localeCompare(b.titulo, 'es') },
  calificacion: { t: 'Mejor calificados', f: (a, b) => b.calificacion - a.calificacion },
  avance: { t: 'Mayor avance', f: (a, b) => b.porcentaje - a.porcentaje },
}
const FILTRO_CAT = { todos: 'Todos', ...CATS_PL }

function Tarjeta({ item, i, abrir }) {
  return (
    <button className="card" style={{ animationDelay: `${i * 30}ms` }} onClick={abrir}>
      <Cover categoria={item.categoria} />
      <div className="card-b">
        <div className="row"><Badge estado={item.estado} /><Stars value={item.calificacion} size={14} /></div>
        <h3>{item.titulo}</h3>
        <p className="muted small">{[item.creador, item.anio].filter(Boolean).join(' · ')}</p>
        <Progreso item={item} />
      </div>
    </button>
  )
}

export default function Biblioteca() {
  const navigate = useNavigate()
  const { manejarError } = useSesion()
  const [todos, setTodos] = useState(null)
  const [cat, setCat] = useState('todos')
  const [estado, setEstado] = useState('todos')
  const [q, setQ] = useState('')
  const [orden, setOrden] = useState('recientes')

  useEffect(() => { contenidos.listar().then(setTodos).catch(manejarError) }, [manejarError])

  const lista = useMemo(() => (todos || []).filter((i) =>
    (cat === 'todos' || i.categoria === cat) && (estado === 'todos' || i.estado === estado) &&
    i.titulo.toLowerCase().includes(q.trim().toLowerCase())).sort(ORDEN[orden].f), [todos, cat, estado, q, orden])

  const items = todos || []
  const n = (fn) => items.filter(fn).length
  const calificados = items.filter((i) => i.calificacion > 0)
  const promedio = calificados.length ? (calificados.reduce((s, i) => s + i.calificacion, 0) / calificados.length).toFixed(1) : '–'
  const filtrando = cat !== 'todos' || estado !== 'todos' || q
  const abrir = (id) => () => navigate(`/contenidos/${id}`)
  // RF-05: con "Todos", la biblioteca se organiza por categoría.
  const grupos = cat === 'todos' ? Object.keys(CATS_PL).map((k) => [k, lista.filter((i) => i.categoria === k)]).filter(([, l]) => l.length) : [[cat, lista]]

  return (
    <div className="lib">
      <aside className="side">
        <p className="side-t">Categoría</p>
        {Object.entries(FILTRO_CAT).map(([k, v]) => (
          <button key={k} className={cat === k ? 'side-i on' : 'side-i'} onClick={() => setCat(k)}>
            {v}<span>{k === 'todos' ? items.length : n((i) => i.categoria === k)}</span>
          </button>
        ))}
        <p className="side-t">Estado</p>
        {['todos', ...Object.keys(ESTADOS)].map((k) => (
          <button key={k} className={estado === k ? 'side-i on' : 'side-i'} onClick={() => setEstado(k)}>
            {k === 'todos' ? 'Todos' : ESTADOS[k]}<span>{k === 'todos' ? items.length : n((i) => i.estado === k)}</span>
          </button>
        ))}
      </aside>
      <section className="main">
        <div className="main-head">
          <div><h1>Mi biblioteca</h1><p className="muted">Todo lo que juegas, lees y ves, en un solo lugar.</p></div>
          <button className="btn primary" onClick={() => navigate('/contenidos/nuevo')}>+ Agregar contenido</button>
        </div>
        <div className="stats">
          <div className="stat"><b>{todos ? items.length : '…'}</b><span>contenidos</span></div>
          <div className="stat"><b>{todos ? n((i) => i.estado === 'en_progreso') : '…'}</b><span>en progreso</span></div>
          <div className="stat"><b>{todos ? n((i) => i.estado === 'terminado') : '…'}</b><span>terminados</span></div>
          <div className="stat"><b>{todos ? promedio : '…'} <small>★</small></b><span>calificación promedio</span></div>
        </div>
        <div className="tools">
          <input className="search" type="search" placeholder="Buscar por título…" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Buscar por título" />
          <select value={orden} onChange={(e) => setOrden(e.target.value)} aria-label="Ordenar">
            {Object.entries(ORDEN).map(([k, v]) => <option key={k} value={k}>{v.t}</option>)}
          </select>
        </div>
        <div className="chips mobile-only">
          {Object.entries(FILTRO_CAT).map(([k, v]) => <button key={k} className={cat === k ? 'chip on' : 'chip'} onClick={() => setCat(k)}>{v}</button>)}
          <select value={estado} onChange={(e) => setEstado(e.target.value)} aria-label="Filtrar por estado">
            <option value="todos">Estado: todos</option>
            {Object.entries(ESTADOS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
        {filtrando && todos && <p className="muted small filtros">{lista.length} de {items.length} contenidos · <button className="linklike" onClick={() => { setCat('todos'); setEstado('todos'); setQ('') }}>Quitar filtros</button></p>}
        {!todos ? <Skeleton /> : lista.length === 0 ? (
          <div className="empty">
            <p><b>{items.length === 0 ? 'Tu biblioteca está vacía.' : 'No hay contenidos con esos filtros.'}</b></p>
            <p className="muted">{items.length === 0 ? 'Agrega tu primer videojuego, libro o película.' : 'Quita los filtros o revisa lo que escribiste en el buscador.'}</p>
            {items.length === 0 && <button className="btn primary sp" onClick={() => navigate('/contenidos/nuevo')}>+ Agregar contenido</button>}
          </div>
        ) : grupos.map(([k, l]) => (
          <section key={k} className="grupo">
            {cat === 'todos' && <h2 className="grupo-t">{CATS_PL[k]} <span>{l.length}</span></h2>}
            <div className="grid">{l.map((i, idx) => <Tarjeta key={i.id} item={i} i={idx} abrir={abrir(i.id)} />)}</div>
          </section>
        ))}
      </section>
      <button className="fab mobile-only" onClick={() => navigate('/contenidos/nuevo')}>+ Agregar</button>
    </div>
  )
}
