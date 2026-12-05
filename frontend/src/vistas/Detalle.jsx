import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { contenidos } from '../api/cliente.js'
import { Badge, Cover, Modal, Progreso, Stars, toast } from '../componentes/ui.jsx'
import { useSesion } from '../sesion.jsx'
import { avance, CREADOR, ESTADOS, primerError } from '../utilidades/formato.js'
import NoEncontrado from './NoEncontrado.jsx'

export default function Detalle() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { manejarError } = useSesion()
  const [item, setItem] = useState(null)
  const [noExiste, setNoExiste] = useState('')
  const [valor, setValor] = useState('')
  const [cal, setCal] = useState(0)
  const [resena, setResena] = useState('')
  const [confirmar, setConfirmar] = useState(false)
  const [errAvance, setErrAvance] = useState('')
  const [ocupado, setOcupado] = useState(false)

  const cargar = (i) => { setItem(i); setValor(String(i.valor || 0)); setCal(i.calificacion || 0); setResena(i.resena || '') }
  useEffect(() => {
    contenidos.obtener(id).then(cargar).catch((e) => (e.status === 404 ? setNoExiste(e.data) : manejarError(e)))
  }, [id, manejarError])

  if (noExiste) return <NoEncontrado mensaje={noExiste} />
  if (!item) return <div className="detail"><p className="muted">Cargando…</p></div>

  const a = avance(item)
  const accion = async (fn) => { setOcupado(true); try { await fn() } finally { setOcupado(false) } }
  const registrarAvance = () => accion(async () => {
    setErrAvance('')
    try {
      const antes = item.estado
      const n = await contenidos.registrarProgreso(id, valor)
      cargar(n)
      toast(n.estado !== antes ? `Avance registrado. Ahora está ${ESTADOS[n.estado].toLowerCase()}.` : 'Avance registrado.')
    } catch (x) { if (x.status === 400) setErrAvance(primerError(x.data)); else manejarError(x) }
  })
  const cambiarEstado = (e) => accion(async () => {
    try { cargar(await contenidos.cambiarEstado(id, e)); toast(`Estado cambiado a ${ESTADOS[e].toLowerCase()}.`) } catch (x) { manejarError(x) }
  })
  const valorar = () => accion(async () => {
    try { cargar(await contenidos.guardarValoracion(id, { calificacion: cal, resena })); toast('Valoración guardada.') }
    catch (x) { x.status === 400 ? toast(primerError(x.data), 'warn') : manejarError(x) }
  })
  const quitarValoracion = () => accion(async () => {
    try { await contenidos.eliminarValoracion(id); cargar({ ...item, calificacion: 0, resena: '' }); toast('Valoración eliminada.') } catch (x) { manejarError(x) }
  })
  const eliminar = () => accion(async () => {
    try { await contenidos.eliminar(id); toast(`«${item.titulo}» se eliminó.`); navigate('/biblioteca', { replace: true }) } catch (x) { manejarError(x) }
  })

  return (
    <div className="detail">
      <Link className="back" to="/biblioteca">← Volver a mi biblioteca</Link>
      <div className="detail-g">
        <div className="panel">
          <Cover categoria={item.categoria} big />
          <div className="row"><Badge estado={item.estado} /><Stars value={item.calificacion} size={16} /></div>
          <h1 className="sp">{item.titulo}</h1>
          <dl className="meta">
            {item.creador && <><dt>{CREADOR[item.categoria]}</dt><dd>{item.creador}</dd></>}
            {item.anio && <><dt>Año</dt><dd>{item.anio}</dd></>}
            {item.genero && <><dt>Género</dt><dd>{item.genero}</dd></>}
            {item.categoria === 'libro' && <><dt>Páginas</dt><dd>{item.total}</dd></>}
            {item.categoria === 'pelicula' && <><dt>Duración</dt><dd>{item.total} min</dd></>}
            {item.plataforma && <><dt>Plataforma</dt><dd>{item.plataforma}</dd></>}
          </dl>
          <div className="actions left">
            <button className="btn ghost small" onClick={() => navigate(`/contenidos/${id}/editar`)}>Editar</button>
            <button className="btn danger small" onClick={() => setConfirmar(true)}>Eliminar</button>
          </div>
        </div>
        <div className="stack">
          <div className="panel">
            <h2>Estado y avance</h2>
            <div className="seg">
              {Object.entries(ESTADOS).map(([k, v]) => <button key={k} className={item.estado === k ? 'on' : ''} disabled={ocupado} onClick={() => cambiarEstado(k)}>{v}</button>)}
            </div>
            <div className="field"><p className="flabel">{a.unidad}</p>
              <div className="inline">
                <button type="button" className="btn ghost step" onClick={() => setValor(String(Math.max(0, Number(valor) - a.paso)))} aria-label="Restar">−</button>
                <input type="number" min="0" max={a.tope} value={valor} onChange={(e) => setValor(e.target.value)} aria-label={a.unidad} />
                <button type="button" className="btn ghost step" onClick={() => setValor(String(Math.min(a.tope, Number(valor) + a.paso)))} aria-label="Sumar">+</button>
                <button className="btn primary" disabled={ocupado} onClick={registrarAvance}>Registrar avance</button>
              </div>
            </div>
            {errAvance && <p className="err">⚠ {errAvance}</p>}
            <Progreso item={item} big />
            <p className="muted small">El porcentaje y el estado se calculan solos al registrar el avance.</p>
          </div>
          <div className="panel">
            <h2>Calificación y reseña</h2>
            <Stars value={cal} onChange={setCal} size={30} />
            <label>Reseña (opcional)<textarea maxLength={500} rows={3} value={resena} onChange={(e) => setResena(e.target.value)} placeholder="¿Qué te pareció?" /></label>
            <p className={`small right ${resena.length > 450 ? 'warnc' : 'muted'}`}>{resena.length}/500</p>
            <div className="actions">
              {item.calificacion > 0 && <button className="btn ghost small" disabled={ocupado} onClick={quitarValoracion}>Eliminar valoración</button>}
              <button className="btn primary" disabled={!cal || ocupado} onClick={valorar}>Guardar valoración</button>
            </div>
          </div>
        </div>
      </div>
      {confirmar && (
        <Modal onClose={() => setConfirmar(false)}>
          <h2>¿Eliminar «{item.titulo}»?</h2>
          <p className="muted">También se borran su avance y su calificación. Esta acción no se puede deshacer.</p>
          <div className="actions"><button className="btn ghost" onClick={() => setConfirmar(false)}>Cancelar</button><button className="btn danger" disabled={ocupado} onClick={eliminar}>Eliminar</button></div>
        </Modal>
      )}
    </div>
  )
}
