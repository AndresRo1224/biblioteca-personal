import { useEffect, useState } from 'react'
import { apiLog } from '../api/client.js'
import { resumenAvance } from '../domain/progreso.js'

export const CATS = { libro: 'Libro', pelicula: 'Película', videojuego: 'Videojuego' }
export const CATS_PL = { todos: 'Todos', libro: 'Libros', pelicula: 'Películas', videojuego: 'Videojuegos' }
export const ESTADOS = { pendiente: 'Pendiente', en_progreso: 'En progreso', terminado: 'Terminado' }

export function Logo() {
  return (
    <span className="logo" aria-hidden="true">
      <i style={{ height: 14, background: 'var(--amber)' }} /><i style={{ height: 20, background: 'var(--paper)' }} /><i style={{ height: 11, background: 'var(--blue)' }} />
    </span>
  )
}

export function Stars({ value = 0, onChange, size = 18 }) {
  const [hover, setHover] = useState(0)
  const v = hover || value
  return (
    <span className="stars" aria-label={`Calificación: ${value} de 5`} onMouseLeave={() => setHover(0)}>
      {[1, 2, 3, 4, 5].map((n) => (
        <button key={n} type="button" className={n <= v ? 'star on' : 'star'} style={{ fontSize: size }}
          onMouseEnter={onChange ? () => setHover(n) : undefined}
          onClick={onChange ? () => onChange(n) : undefined} disabled={!onChange} aria-label={`${n} estrellas`}>★</button>
      ))}
    </span>
  )
}

export function Badge({ estado }) { return <span className={`badge b-${estado}`}>{ESTADOS[estado]}</span> }

export function Progreso({ item, big }) {
  const r = resumenAvance(item)
  return (
    <>
      <div className={big ? 'bar big' : 'bar'} role="progressbar" aria-valuenow={r.porcentaje} aria-valuemin="0" aria-valuemax="100"><i style={{ width: `${r.porcentaje}%` }} /></div>
      <p className="muted small">{r.etiqueta}</p>
    </>
  )
}

export function Cover({ categoria, big }) {
  return (
    <div className={`cover c-${categoria}${big ? ' big' : ''}`}>
      <svg className="cover-art" viewBox="0 0 120 80" aria-hidden="true">
        {categoria === 'libro' && <g fill="none" stroke="rgba(255,255,255,.75)" strokeWidth="4" strokeLinejoin="round"><path d="M20 20 q20 -8 40 0 v44 q-20 -8 -40 0z" /><path d="M60 20 q20 -8 40 0 v44 q-20 -8 -40 0z" /></g>}
        {categoria === 'pelicula' && <g fill="none" stroke="rgba(255,255,255,.75)" strokeWidth="4"><rect x="26" y="18" width="68" height="44" rx="6" /><path d="M52 30 l18 10 -18 10z" fill="rgba(255,255,255,.75)" /></g>}
        {categoria === 'videojuego' && <g fill="none" stroke="rgba(255,255,255,.75)" strokeWidth="4" strokeLinecap="round"><rect x="22" y="26" width="76" height="34" rx="17" /><path d="M42 36 v14 M35 43 h14" /><circle cx="76" cy="39" r="2.5" fill="rgba(255,255,255,.75)" /><circle cx="84" cy="47" r="2.5" fill="rgba(255,255,255,.75)" /></g>}
      </svg>
      <span>{CATS[categoria]}</span>
    </div>
  )
}

export function Modal({ children, onClose }) {
  useEffect(() => { const f = (e) => e.key === 'Escape' && onClose(); addEventListener('keydown', f); return () => removeEventListener('keydown', f) }, [onClose])
  return <div className="modal" onClick={onClose}><div className="panel" onClick={(e) => e.stopPropagation()}>{children}</div></div>
}

export function Skeleton({ n = 6 }) {
  return <div className="grid">{Array.from({ length: n }, (_, i) => <div key={i} className="card sk"><div className="cover" /><div className="card-b"><i /><i /><i /></div></div>)}</div>
}

/* Avisos */
let pushToast = () => {}
export const toast = (t, kind = 'ok') => pushToast(t, kind)
export function Toasts() {
  const [list, setList] = useState([])
  useEffect(() => {
    pushToast = (text, kind) => { const id = Math.random(); setList((l) => [...l, { id, text, kind }]); setTimeout(() => setList((l) => l.filter((x) => x.id !== id)), 2600) }
  }, [])
  return <div className="toasts">{list.map((t) => <p key={t.id} className={`toast ${t.kind}`}>{t.kind === 'ok' ? '✓' : '⚠'} {t.text}</p>)}</div>
}

/* Consola de peticiones a la API (apoyo para la sustentación) */
export function ApiConsole({ onClose }) {
  const [, setN] = useState(0)
  useEffect(() => apiLog.subscribe(() => setN((n) => n + 1)), [])
  const rows = apiLog.all()
  return (
    <aside className="console">
      <div className="console-h"><b>Peticiones a la API</b><button className="linklike" onClick={onClose}>Cerrar</button></div>
      <p className="console-n">Así llama el frontend a la API REST (rutas y códigos del manual técnico).</p>
      {rows.length === 0 && <p className="console-n">Todavía no hay peticiones. Usa la aplicación y aparecerán aquí.</p>}
      <ul>
        {rows.map((r, i) => (
          <li key={i}><span className={`m m-${r.method}`}>{r.method}</span><code>{r.ruta}</code><span className={`s s-${String(r.status)[0]}`}>{r.status}</span><span className="ms">{r.ms} ms</span></li>
        ))}
      </ul>
    </aside>
  )
}
