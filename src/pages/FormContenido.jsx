import { useEffect, useState } from 'react'
import { contenidos } from '../api/client.js'
import { navigate, Link } from '../router.jsx'
import { CATS } from '../components/ui.jsx'
import { toast } from '../components/ui.jsx'

const VACIO = { categoria: 'libro', titulo: '', creador: '', anio: '', genero: '', total: '', plataforma: '' }

export default function FormContenido({ id, onError }) {
  const editando = Boolean(id)
  const [f, setF] = useState(editando ? null : VACIO)
  const [err, setErr] = useState({})
  const [guardando, setGuardando] = useState(false)

  useEffect(() => { if (editando) contenidos.obtener(id).then((i) => setF({ ...VACIO, ...i, total: i.categoria === 'videojuego' ? '' : i.total })).catch(onError) }, [id, editando, onError])
  if (!f) return <div className="panel wide"><p className="muted">Cargando…</p></div>

  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = async (e) => {
    e.preventDefault(); setErr({}); setGuardando(true)
    try {
      const r = editando ? await contenidos.editar(id, f) : await contenidos.crear(f)
      toast(editando ? 'Cambios guardados.' : 'Contenido agregado como pendiente.')
      navigate(`/contenidos/${r.id}`, { replace: !editando })
    } catch (x) { if (x.status === 400) setErr(x.data); else onError(x) }
    finally { setGuardando(false) }
  }
  const creador = f.categoria === 'libro' ? 'Autor' : f.categoria === 'pelicula' ? 'Director' : 'Estudio'
  const E = (k) => err[k] && <span className="err">⚠ {err[k]}</span>
  return (
    <form className="panel wide" onSubmit={submit} noValidate>
      <Link className="back" to={editando ? `/contenidos/${id}` : '/biblioteca'}>← {editando ? 'Volver al detalle' : 'Volver a mi biblioteca'}</Link>
      <h1>{editando ? 'Editar contenido' : 'Agregar contenido'}</h1>
      <p className="muted">{editando ? 'Cambia los datos y guarda. La categoría no se puede cambiar.' : 'Se guardará como pendiente, con 0 % de avance.'}</p>
      <p className="lbl">Categoría</p>
      <div className="seg">
        {Object.entries(CATS).map(([k, v]) => (
          <button type="button" key={k} disabled={editando} className={f.categoria === k ? 'on' : ''} onClick={() => setF({ ...f, categoria: k })}>{v}</button>
        ))}
      </div>
      <label>Título *<input className={err.titulo ? 'bad' : ''} value={f.titulo} onChange={set('titulo')} maxLength={150} />{E('titulo')}</label>
      <div className="cols">
        <label>{creador}<input value={f.creador} onChange={set('creador')} /></label>
        <label>Año<input className={err.anio ? 'bad' : ''} type="number" value={f.anio} onChange={set('anio')} />{E('anio')}</label>
      </div>
      <div className="cols">
        <label>Género<input value={f.genero} onChange={set('genero')} /></label>
        {f.categoria === 'libro' && <label>Total de páginas *<input className={err.total ? 'bad' : ''} type="number" min="1" value={f.total} onChange={set('total')} />{E('total')}</label>}
        {f.categoria === 'pelicula' && <label>Duración (minutos) *<input className={err.total ? 'bad' : ''} type="number" min="1" value={f.total} onChange={set('total')} />{E('total')}</label>}
        {f.categoria === 'videojuego' && <label>Plataforma<input value={f.plataforma} onChange={set('plataforma')} placeholder="PC, PlayStation, Switch…" /></label>}
      </div>
      <p className="muted small sp">{f.categoria === 'libro' ? 'El avance se medirá por páginas.' : f.categoria === 'pelicula' ? 'El avance se medirá por minutos.' : 'El avance se medirá en porcentaje.'}</p>
      <div className="actions">
        <button type="button" className="btn ghost" onClick={() => navigate(editando ? `/contenidos/${id}` : '/biblioteca')}>Cancelar</button>
        <button className="btn primary" disabled={guardando}>{guardando ? 'Guardando…' : 'Guardar'}</button>
      </div>
    </form>
  )
}
