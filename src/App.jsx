import { useCallback, useEffect, useState } from 'react'
import * as api from './api/client.js'
import { Link, match, navigate, usePath } from './router.jsx'
import { ApiConsole, Logo, Toasts, toast } from './components/ui.jsx'
import { Login, Registro } from './pages/Acceso.jsx'
import Biblioteca from './pages/Biblioteca.jsx'
import FormContenido from './pages/FormContenido.jsx'
import Detalle from './pages/Detalle.jsx'
import Acerca from './pages/Acerca.jsx'
import NoEncontrado from './pages/NoEncontrado.jsx'

const PUBLICAS = ['/login', '/registro']

export default function App() {
  const path = usePath()
  const [user, setUser] = useState(() => api.sesion())
  const [consola, setConsola] = useState(false)
  const [aviso, setAviso] = useState('')
  const [noEncontrado, setNoEncontrado] = useState('')
  const [servidor, setServidor] = useState(null)
  useEffect(() => { api.estadoServidor().then(setServidor) }, [])

  // Rutas protegidas: sin sesión se redirige al inicio de sesión.
  useEffect(() => {
    if (!user && !PUBLICAS.includes(path)) navigate('/login', { replace: true })
    else if (user && (PUBLICAS.includes(path) || path === '/')) navigate('/biblioteca', { replace: true })
    setNoEncontrado('')
  }, [user, path])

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
  else if (path === '/acerca') page = <Acerca />
  else page = <NoEncontrado />

  return (
    <div className="app">
      {api.MODO === 'api' ? (
        <div className="demo api-on"><span className="dot" />{servidor ? `Conectado a la API REST en Django · datos ${servidor.base_de_datos === 'MongoDB Atlas' ? 'en MongoDB Atlas' : 'en memoria (sin MongoDB Atlas)'}` : 'Conectando con la API REST en Django…'}</div>
      ) : (
        <div className="demo">Modo demostración: los datos se guardan en este navegador. La versión final usa la API en Django y MongoDB Atlas.
          <button className="linklike" onClick={() => { api.reiniciarDemo(); setUser(null); navigate('/login', { replace: true }); toast('Se reinició la demostración.') }}>Reiniciar demo</button></div>
      )}
      {user && (
        <header className="top">
          <Link className="brand" to="/biblioteca"><Logo /> Biblioteca personal</Link>
          <nav className="top-right">
            <Link className={path === '/biblioteca' ? 'nav on' : 'nav'} to="/biblioteca">Mi biblioteca</Link>
            <Link className={path === '/acerca' ? 'nav on' : 'nav'} to="/acerca">Acerca del proyecto</Link>
            <button className={consola ? 'nav on' : 'nav'} onClick={() => setConsola(!consola)}>API</button>
            <span className="user" title={user.correo}><span className="avatar">{user.nombre.slice(0, 1)}</span>{user.nombre}</span>
            <button className="btn ghost small" onClick={logout}>Cerrar sesión</button>
          </nav>
        </header>
      )}
      <main className={user ? 'wrap' : ''}>{page}</main>
      {user && <footer className="foot">Ingeniería del Software A194 · UTS · Rangel, Oñate, Gómez e Idárraga · v1.0</footer>}
      {consola && <ApiConsole onClose={() => setConsola(false)} />}
      <Toasts />
    </div>
  )
}
