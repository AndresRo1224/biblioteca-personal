import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { contenidos } from '../api/cliente.js'
import { toast } from '../componentes/ui.jsx'
import { useSesion } from '../sesion.jsx'
import { CATS, CREADOR } from '../utilidades/formato.js'
import NoEncontrado from './NoEncontrado.jsx'

const VACIO = { categoria: 'libro', titulo: '', creador: '', anio: '', genero: '', total: '', plataforma: '' }

export default function FormContenido({ editar = false }) {
  const { id } = useParams()
  const navigate = useNavigate()
  const { manejarError } = useSesion()
  const [f, setF] = useState(editar ? null : VACIO)
  const [err, setErr] = useState({})
  const [guardando, setGuardando] = useState(false)
  const [noExiste, setNoExiste] = useState('')

  useEffect(() => {
    if (!editar) return
    contenidos.obtener(id)
      .then((i) => setF({ ...VACIO, ...i, total: i.categoria === 'videojuego' ? '' : i.total }))
      .catch((e) => (e.status === 404 ? setNoExiste(e.data) : manejarError(e)))
  }, [id, editar, manejarError])

  if (noExiste) return <NoEncontrado mensaje={noExiste} />
  if (!f) return <div className="panel wide"><p className="muted">Cargando…</p></div>

  const volver = editar ? `/contenidos/${id}` : '/biblioteca'
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const enviar = async (e) => {
    e.preventDefault(); setErr({})
    if (!f.titulo.trim()) return setErr({ titulo: 'El título es obligatorio.' })
    setGuardando(true)
    try {
      const r = editar ? await contenidos.editar(id, f) : await contenidos.crear(f)
      toast(editar ? 'Cambios guardados.' : 'Contenido agregado como pendiente.')
      navigate(`/contenidos/${r.id}`, { replace: !editar })
    } catch (x) {
      if (x.status === 400) setErr(typeof x.data === 'object' ? x.data : { general: x.data })
      else manejarError(x)
    } finally { setGuardando(false) }
  }
  const E = (k) => err[k] && <span className="err">⚠ {err[k]}</span>
  return (
    <form className="panel wide" onSubmit={enviar} noValidate>
      <Link className="back" to={volver}>← {editar ? 'Volver al detalle' : 'Volver a mi biblioteca'}</Link>
      <h1>{editar ? 'Editar contenido' : 'Agregar contenido'}</h1>
      <p className="muted">{editar ? 'Cambia los datos y guarda. La categoría no se puede cambiar.' : 'Se guardará como pendiente, con 0 % de avance.'}</p>
      <p className="lbl">Categoría</p>
      <div className="seg">
        {Object.entries(CATS).map(([k, v]) => (
          <button type="button" key={k} disabled={editar} className={f.categoria === k ? 'on' : ''} onClick={() => setF({ ...f, categoria: k })}>{v}</button>
        ))}
      </div>
      {E('categoria')}
      <label>Título *<input className={err.titulo ? 'bad' : ''} value={f.titulo} onChange={set('titulo')} maxLength={150} />{E('titulo')}</label>
      <div className="cols">
        <label>{CREADOR[f.categoria]}<input value={f.creador} onChange={set('creador')} maxLength={120} /></label>
        <label>Año<input className={err.anio ? 'bad' : ''} type="number" value={f.anio} onChange={set('anio')} />{E('anio')}</label>
      </div>
      <div className="cols">
        <label>Género<input value={f.genero} onChange={set('genero')} maxLength={60} /></label>
        {f.categoria === 'libro' && <label>Total de páginas *<input className={err.total ? 'bad' : ''} type="number" min="1" value={f.total} onChange={set('total')} />{E('total')}</label>}
        {f.categoria === 'pelicula' && <label>Duración (minutos) *<input className={err.total ? 'bad' : ''} type="number" min="1" value={f.total} onChange={set('total')} />{E('total')}</label>}
        {f.categoria === 'videojuego' && <label>Plataforma<input value={f.plataforma} onChange={set('plataforma')} placeholder="PC, PlayStation, Switch…" maxLength={60} /></label>}
      </div>
      <p className="muted small sp">{f.categoria === 'libro' ? 'El avance se medirá por páginas.' : f.categoria === 'pelicula' ? 'El avance se medirá por minutos.' : 'El avance se medirá en porcentaje.'}</p>
      {err.general && <p className="err">⚠ {err.general}</p>}
      <div className="actions">
        <button type="button" className="btn ghost" onClick={() => navigate(volver)}>Cancelar</button>
        <button className="btn primary" disabled={guardando}>{guardando ? 'Guardando…' : 'Guardar'}</button>
      </div>
    </form>
  )
}
