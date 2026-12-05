import { useCallback, useEffect, useState } from 'react'
import * as api from './api/client.js'
import { Link, match, navigate, usePath } from './router.jsx'
import { ApiConsole, Logo, Toasts, toast } from './components/ui.jsx'
import { Login, Registro } from './pages/Acceso.jsx'
import Biblioteca from './pages/Biblioteca.jsx'
import FormContenido from './pages/FormContenido.jsx'
import Detalle from './pages/Detalle.jsx'
import NoEncontrado from './pages/NoEncontrado.jsx'

const PUBLICAS = ['/login', '/registro']

export default function App() {
  const path = usePath()
  const [user, setUser] = useState(() => api.sesion())
  const [consola, setConsola] = useState(false)
  const [aviso, setAviso] = useState('')
  const [noEncontrado, setNoEncontrado] = useState('')

  // Rutas protegidas: sin sesión se redirige al inicio de sesión.
  useEffect(() => {
    if (!user && !PUBLICAS.includes(path)) navigate('/login', { replace: true })
    else if (user && (PUBLICAS.includes(path) || path === '/')) navigate('/biblioteca', { replace: true })
    setNoEncontrado('')
  }, [user, path])

  useEffect(() => {
    const f = (e) => { if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'a') { e.preventDefault(); setConsola((c) => !c) } }
    addEventListener('keydown', f); return () => removeEventListener('keydown', f)
  }, [])

  const onError = useCallback((e) => {
    if (e.status === 401) { api.cerrarSesion(); setUser(null); setAviso('Tu sesión venció. Vuelve a iniciar sesión.') }
    else if (e.status === 404) setNoEncontrado(e.data)
    else toast(typeof e.data === 'string' ? e.data : 'Algo salió mal. Intenta de nuevo.', 'warn')
  }, [])

  const login = (u, nuevo) => { setAviso(''); setUser(u); navigate('/biblioteca', { replace: true }); toast(nuevo ? `¡Bienvenido, ${u.nombre}! Tu biblioteca está lista.` : `Hola de nuevo, ${u.nombre}.`) }
  const logout = () => { api.cerrarSesion(); setUser(null); navigate('/login', { replace: true }) }

  let page
  let m
  if (!user) page = path === '/registro' ? <Registro onLogin={login} /> : <Login onLogin={login} aviso={aviso} />
  else if (noEncontrado) page = <NoEncontrado mensaje={noEncontrado} />
  else if (path === '/biblioteca' || path === '/' || PUBLICAS.includes(path)) page = <Biblioteca onError={onError} />
  else if (path === '/contenidos/nuevo') page = <FormContenido key="nuevo" onError={onError} />
  else if ((m = match('/contenidos/:id/editar', path))) page = <FormContenido key={`e-${m.id}`} id={m.id} onError={onError} />
  else if ((m = match('/contenidos/:id', path))) page = <Detalle key={m.id} id={m.id} onError={onError} />
  else page = <NoEncontrado />

  return (
    <div className="app">
      {user && (
        <header className="top">
          <Link className="brand" to="/biblioteca"><Logo /> Biblioteca personal</Link>
          <nav className="top-right">
            <Link className={path === '/biblioteca' ? 'nav on' : 'nav'} to="/biblioteca">Mi biblioteca</Link>
            <span className="user" title={user.correo}><span className="avatar">{user.nombre.slice(0, 1)}</span>{user.nombre}</span>
            <button className="btn ghost small" onClick={logout}>Cerrar sesión</button>
          </nav>
        </header>
      )}
      <main className={user ? 'wrap' : ''}>{page}</main>
      {consola && <ApiConsole onClose={() => setConsola(false)} />}
      <Toasts />
    </div>
  )
}
