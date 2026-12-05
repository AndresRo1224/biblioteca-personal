// Campo de título con sugerencias de catálogos públicos (Open Library, iTunes, Wikidata).
// Mientras el usuario escribe, consulta la API y muestra las coincidencias; al elegir una,
// el formulario se llena con sus datos. Si no hay resultados, el campo funciona como uno normal.
import { useEffect, useRef, useState } from 'react'
import { catalogo } from '../api/cliente.js'

const ESPERA_TECLEO = 400
const MINIMO = 3

export function detalleSugerencia(s) {
  if (s.total_paginas) return `${s.total_paginas} páginas`
  if (s.duracion_minutos) return `${s.duracion_minutos} min`
  return s.plataforma || ''
}

function Miniatura({ src, categoria }) {
  const [fallo, setFallo] = useState(false)
  return (
    <span className={`sug-img c-${categoria}`} aria-hidden="true">
      {src && !fallo && <img src={src} alt="" loading="lazy" onError={() => setFallo(true)} />}
    </span>
  )
}

export default function BuscadorTitulo({ id, categoria, value, onChange, onElegir, activo = true, invalido = false }) {
  const [abierto, setAbierto] = useState(false)
  const [cargando, setCargando] = useState(false)
  const [resultados, setResultados] = useState([])
  const [buscado, setBuscado] = useState('')
  const [fallo, setFallo] = useState(false)
  const [marcado, setMarcado] = useState(-1)
  const elegido = useRef('')
  const lista = `${id}-sugerencias`

  useEffect(() => {
    const texto = value.trim()
    if (!activo || texto.length < MINIMO || texto === elegido.current) {
      setCargando(false); setResultados([]); setBuscado(''); setAbierto(false)
      return undefined
    }
    const control = new AbortController()
    const reloj = setTimeout(async () => {
      setCargando(true); setAbierto(true)
      try {
        const r = await catalogo.buscar(categoria, texto, control.signal)
        setResultados(r); setBuscado(texto); setMarcado(-1); setFallo(false)
      } catch (e) {
        if (e.name === 'AbortError') return
        setResultados([]); setBuscado(texto); setFallo(true) // el formulario se puede llenar a mano
      }
      setCargando(false)
    }, ESPERA_TECLEO)
    return () => { clearTimeout(reloj); control.abort() }
  }, [value, categoria, activo])

  const elegir = (s) => {
    elegido.current = s.titulo.trim()
    setAbierto(false); setResultados([])
    onElegir(s)
  }

  const teclas = (e) => {
    if (!abierto || cargando) return
    if (e.key === 'ArrowDown' && resultados.length) { e.preventDefault(); setMarcado((m) => (m + 1) % resultados.length) }
    else if (e.key === 'ArrowUp' && resultados.length) { e.preventDefault(); setMarcado((m) => (m <= 0 ? resultados.length - 1 : m - 1)) }
    else if (e.key === 'Enter' && marcado >= 0) { e.preventDefault(); elegir(resultados[marcado]) }
    else if (e.key === 'Escape') { e.preventDefault(); setAbierto(false) }
  }

  const visible = abierto && (cargando || buscado)
  const fuentes = [...new Set(resultados.map((r) => r.fuente))].join(' y ')
  return (
    <div className="combo">
      <input
        id={id} className={invalido ? 'bad' : ''} value={value} maxLength={150} autoComplete="off"
        role="combobox" aria-autocomplete="list" aria-expanded={Boolean(visible)} aria-controls={lista}
        aria-activedescendant={marcado >= 0 ? `${lista}-${marcado}` : undefined}
        onChange={(e) => { elegido.current = ''; onChange(e.target.value) }}
        onKeyDown={teclas}
        onFocus={() => buscado && setAbierto(true)}
        onBlur={() => setAbierto(false)}
      />
      {cargando && <span className="combo-spin" aria-hidden="true" />}
      {visible && (
        <ul className="sugerencias" id={lista} role="listbox" aria-label="Coincidencias en catálogos">
          {cargando && !resultados.length && <li className="sug-estado">Buscando coincidencias…</li>}
          {!cargando && !resultados.length && (
            <li className="sug-estado">{fallo ? 'La búsqueda no está disponible en este momento.' : 'No encontramos coincidencias.'} Puedes llenar los datos a mano.</li>
          )}
          {resultados.map((s, i) => (
            <li
              key={`${s.titulo}-${s.creador}-${i}`} id={`${lista}-${i}`} role="option" aria-selected={i === marcado}
              className={`sug${i === marcado ? ' on' : ''}`}
              onMouseDown={(e) => { e.preventDefault(); elegir(s) }}
              onMouseEnter={() => setMarcado(i)}
            >
              <Miniatura src={s.imagen} categoria={categoria} />
              <span className="sug-txt">
                <strong>{s.titulo}</strong>
                <small>{[s.creador, s.anio].filter(Boolean).join(' · ') || 'Sin autor ni año'}</small>
                {(s.genero || detalleSugerencia(s)) && <small className="muted">{[s.genero, detalleSugerencia(s)].filter(Boolean).join(' · ')}</small>}
              </span>
            </li>
          ))}
          {!cargando && resultados.length > 0 && <li className="sug-pie" aria-hidden="true">Resultados de {fuentes}</li>}
        </ul>
      )}
    </div>
  )
}
