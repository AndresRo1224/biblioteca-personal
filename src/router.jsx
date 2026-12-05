import { useEffect, useState } from 'react'

// Enrutador mínimo con la History API. Las rutas son las del manual técnico (Tabla 11);
// vercel.json redirige cualquier ruta a index.html para que funcionen al recargar.
const subs = new Set()
export function navigate(to, { replace = false } = {}) {
  if (to === location.pathname) return
  history[replace ? 'replaceState' : 'pushState']({}, '', to)
  window.scrollTo(0, 0)
  subs.forEach((f) => f())
}
if (typeof window !== 'undefined') window.addEventListener('popstate', () => subs.forEach((f) => f()))

export function usePath() {
  const [p, setP] = useState(location.pathname)
  useEffect(() => { const f = () => setP(location.pathname); subs.add(f); return () => subs.delete(f) }, [])
  return p
}

export function match(pattern, path) {
  const a = pattern.split('/').filter(Boolean), b = path.split('/').filter(Boolean)
  if (a.length !== b.length) return null
  const params = {}
  for (let i = 0; i < a.length; i++) {
    if (a[i].startsWith(':')) params[a[i].slice(1)] = decodeURIComponent(b[i])
    else if (a[i] !== b[i]) return null
  }
  return params
}

export function Link({ to, children, ...rest }) {
  return <a href={to} onClick={(e) => { if (e.metaKey || e.ctrlKey) return; e.preventDefault(); navigate(to) }} {...rest}>{children}</a>
}
