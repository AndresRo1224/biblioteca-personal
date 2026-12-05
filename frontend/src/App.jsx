import { useEffect, useState } from 'react'
import { Link, Navigate, NavLink, Outlet, Route, Routes } from 'react-router-dom'
import { ApiConsole, Logo, Toasts } from './componentes/ui.jsx'
import { useSesion } from './sesion.jsx'
import { Login, Registro } from './vistas/Acceso.jsx'
import Biblioteca from './vistas/Biblioteca.jsx'
import Detalle from './vistas/Detalle.jsx'
import FormContenido from './vistas/FormContenido.jsx'
import NoEncontrado from './vistas/NoEncontrado.jsx'

// Rutas protegidas: sin sesión activa se redirige al inicio de sesión (apartado 6.2 del manual técnico).
function RutaProtegida() {
  const { usuario } = useSesion()
  return usuario ? <Marco /> : <Navigate to="/login" replace />
}

function SoloVisitantes() {
  const { usuario } = useSesion()
  return usuario ? <Navigate to="/biblioteca" replace /> : <Outlet />
}

function Marco() {
  const { usuario, salir } = useSesion()
  const [menu, setMenu] = useState(false)
  return (
    <>
      <header className="top">
        <Link className="brand" to="/biblioteca"><Logo /> Biblioteca personal</Link>
        <nav className="top-right">
          <NavLink className={({ isActive }) => (isActive ? 'nav on' : 'nav')} to="/biblioteca">Mi biblioteca</NavLink>
          <span className="user" title={usuario.correo}><span className="avatar">{usuario.nombre.slice(0, 1)}</span>{usuario.nombre}</span>
          <button className="btn ghost small" onClick={salir}>Cerrar sesión</button>
        </nav>
        <button className="menu-btn" aria-label="Menú" aria-expanded={menu} onClick={() => setMenu(!menu)}>≡</button>
        {menu && (
          <div className="menu" onClick={() => setMenu(false)}>
            <p className="menu-user"><span className="avatar">{usuario.nombre.slice(0, 1)}</span><span><b>{usuario.nombre}</b><br />{usuario.correo}</span></p>
            <Link to="/biblioteca">Mi biblioteca</Link>
            <button className="linklike" onClick={salir}>Cerrar sesión</button>
          </div>
        )}
      </header>
      <main className="wrap"><Outlet /></main>
    </>
  )
}

export default function App() {
  const [consola, setConsola] = useState(false)
  useEffect(() => {
    const f = (e) => { if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'a') { e.preventDefault(); setConsola((c) => !c) } }
    addEventListener('keydown', f); return () => removeEventListener('keydown', f)
  }, [])
  return (
    <div className="app">
      <Routes>
        <Route path="/" element={<Navigate to="/biblioteca" replace />} />
        <Route element={<SoloVisitantes />}>
          <Route path="/login" element={<Login />} />
          <Route path="/registro" element={<Registro />} />
        </Route>
        <Route element={<RutaProtegida />}>
          <Route path="/biblioteca" element={<Biblioteca />} />
          <Route path="/contenidos/nuevo" element={<FormContenido />} />
          <Route path="/contenidos/:id" element={<Detalle />} />
          <Route path="/contenidos/:id/editar" element={<FormContenido editar />} />
          <Route path="*" element={<NoEncontrado />} />
        </Route>
      </Routes>
      {consola && <ApiConsole onClose={() => setConsola(false)} />}
      <Toasts />
    </div>
  )
}
