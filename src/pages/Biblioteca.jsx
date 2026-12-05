import { useEffect, useMemo, useState } from 'react'
import { contenidos } from '../api/client.js'
import { navigate } from '../router.jsx'
import { Badge, CATS_PL, Cover, ESTADOS, Progreso, Skeleton, Stars } from '../components/ui.jsx'

const ORDEN = {
  recientes: { t: 'Más recientes', f: (a, b) => b.creado - a.creado },
  titulo: { t: 'Título (A–Z)', f: (a, b) => a.titulo.localeCompare(b.titulo, 'es') },
  calificacion: { t: 'Mejor calificados', f: (a, b) => b.calificacion - a.calificacion },
  avance: { t: 'Mayor avance', f: (a, b) => b.porcentaje - a.porcentaje },
}

export default function Biblioteca({ onError }) {
  const [todos, setTodos] = useState(null)
  const [cat, setCat] = useState('todos')
  const [estado, setEstado] = useState('todos')
  const [q, setQ] = useState('')
  const [orden, setOrden] = useState('recientes')

  useEffect(() => { contenidos.listar().then(setTodos).catch(onError) }, [onError])

  const lista = useMemo(() => (todos || []).filter((i) =>
    (cat === 'todos' || i.categoria === cat) && (estado === 'todos' || i.estado === estado) &&
    i.titulo.toLowerCase().includes(q.trim().toLowerCase())).sort(ORDEN[orden].f), [todos, cat, estado, q, orden])

  const items = todos || []
  const n = (fn) => items.filter(fn).length
  const calificados = items.filter((i) => i.calificacion > 0)
  const promedio = calificados.length ? (calificados.reduce((s, i) => s + i.calificacion, 0) / calificados.length).toFixed(1) : '–'
  const filtrando = cat !== 'todos' || estado !== 'todos' || q

  return (
    <div className="lib">
      <aside className="side">
        <p className="side-t">Categoría</p>
        {Object.entries(CATS_PL).map(([k, v]) => (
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
          <input className="search" placeholder="Buscar por título…" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Buscar por título" />
          <select value={orden} onChange={(e) => setOrden(e.target.value)} aria-label="Ordenar">
            {Object.entries(ORDEN).map(([k, v]) => <option key={k} value={k}>{v.t}</option>)}
          </select>
        </div>
        <div className="chips mobile-only">
          {Object.entries(CATS_PL).map(([k, v]) => <button key={k} className={cat === k ? 'chip on' : 'chip'} onClick={() => setCat(k)}>{v}</button>)}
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
        ) : (
          <div className="grid">
            {lista.map((i, k) => (
              <button key={i.id} className="card" style={{ animationDelay: `${k * 40}ms` }} onClick={() => navigate(`/contenidos/${i.id}`)}>
                <Cover categoria={i.categoria} />
                <div className="card-b">
                  <div className="row"><Badge estado={i.estado} /><Stars value={i.calificacion} size={14} /></div>
                  <h3>{i.titulo}</h3>
                  <p className="muted small">{[i.creador, i.anio].filter(Boolean).join(' · ')}</p>
                  <Progreso item={i} />
                </div>
              </button>
            ))}
          </div>
        )}
      </section>
      <button className="fab mobile-only" onClick={() => navigate('/contenidos/nuevo')}>+ Agregar</button>
    </div>
  )
}
