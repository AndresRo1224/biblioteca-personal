import { useState } from 'react'
import { auth, DEMO, MODO } from '../api/client.js'
import { Link } from '../router.jsx'
import { Logo } from '../components/ui.jsx'

function AuthLayout({ children }) {
  return (
    <div className="auth">
      <div className="auth-hero">
        <div className="brand"><Logo /> Biblioteca personal</div>
        <h1>Tus videojuegos, libros y películas en un solo lugar.</h1>
        <p>Registra lo que juegas, lees o ves, sigue tu avance y califícalo con una reseña corta.</p>
        <ul className="feats">
          <li><b>3 categorías</b> con su propia forma de medir el avance</li>
          <li><b>Estado automático:</b> pendiente, en progreso o terminado</li>
          <li><b>Calificación</b> de 1 a 5 y reseña de hasta 500 caracteres</li>
        </ul>
        <div className="shelf"><i /><i /><i /></div>
      </div>
      <div className="auth-form">{children}</div>
    </div>
  )
}

export function Login({ onLogin, aviso }) {
  const [correo, setCorreo] = useState(DEMO.correo)
  const [contrasena, setContrasena] = useState(DEMO.contrasena)
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const submit = async (e) => {
    e.preventDefault(); setError(''); setCargando(true)
    try { const r = await auth.login({ correo, contrasena }); onLogin(r.usuario) }
    catch (err) { setError(typeof err.data === 'string' ? err.data : 'No se pudo iniciar sesión.') }
    finally { setCargando(false) }
  }
  return (
    <AuthLayout>
      <form className="panel" onSubmit={submit}>
        <h2>Iniciar sesión</h2>
        <p className="muted">Entra a tu biblioteca personal.</p>
        {aviso && <p className="info">{aviso}</p>}
        <label>Correo electrónico<input type="email" value={correo} onChange={(e) => setCorreo(e.target.value)} required autoComplete="email" /></label>
        <label>Contraseña<input type="password" value={contrasena} onChange={(e) => setContrasena(e.target.value)} required autoComplete="current-password" /></label>
        {error && <p className="err">⚠ {error}</p>}
        <button className="btn primary full" disabled={cargando}>{cargando ? 'Entrando…' : 'Iniciar sesión'}</button>
        <p className="muted center sp">¿No tienes cuenta? <Link to="/registro">Regístrate</Link></p>
        <p className="hint">Cuenta de prueba ya escrita: {DEMO.correo} / {DEMO.contrasena}</p>
        {MODO === 'api' && <p className="muted small sp">El servidor gratuito se duerme si nadie lo usa: la primera vez puede tardar cerca de un minuto.</p>}
      </form>
    </AuthLayout>
  )
}

export function Registro({ onLogin }) {
  const [f, setF] = useState({ nombre: '', correo: '', contrasena: '' })
  const [err, setErr] = useState({})
  const [cargando, setCargando] = useState(false)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = async (e) => {
    e.preventDefault(); setErr({}); setCargando(true)
    try { const r = await auth.registro(f); onLogin(r.usuario, true) }
    catch (x) { setErr(typeof x.data === 'object' ? x.data : { general: x.data }) }
    finally { setCargando(false) }
  }
  const campo = (k, label, type = 'text', ac) => (
    <label>{label}<input className={err[k] ? 'bad' : ''} type={type} value={f[k]} onChange={set(k)} autoComplete={ac} />{err[k] && <span className="err">⚠ {err[k]}</span>}</label>
  )
  const fuerza = f.contrasena.length === 0 ? 0 : f.contrasena.length < 8 ? 1 : /\d/.test(f.contrasena) && /[A-Za-z]/.test(f.contrasena) ? 3 : 2
  return (
    <AuthLayout>
      <form className="panel" onSubmit={submit} noValidate>
        <h2>Crear cuenta</h2>
        <p className="muted">Solo toma un minuto.</p>
        {campo('nombre', 'Nombre', 'text', 'name')}
        {campo('correo', 'Correo electrónico', 'email', 'email')}
        {campo('contrasena', 'Contraseña (mínimo 8 caracteres)', 'password', 'new-password')}
        <div className={`fuerza f${fuerza}`}><i /><i /><i /><span>{['', 'Muy corta', 'Aceptable', 'Segura'][fuerza]}</span></div>
        {err.general && <p className="err">⚠ {err.general}</p>}
        <button className="btn primary full" disabled={cargando}>{cargando ? 'Creando cuenta…' : 'Crear cuenta'}</button>
        <p className="muted center sp">¿Ya tienes cuenta? <Link to="/login">Inicia sesión</Link></p>
      </form>
    </AuthLayout>
  )
}
