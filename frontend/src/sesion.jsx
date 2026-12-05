import { createContext, useCallback, useContext, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import * as api from './api/cliente.js'
import { toast } from './componentes/ui.jsx'

const Sesion = createContext(null)
export const useSesion = () => useContext(Sesion)

export function ProveedorSesion({ children }) {
  const navigate = useNavigate()
  const [usuario, setUsuario] = useState(() => api.sesion())
  const [aviso, setAviso] = useState('')

  const entrar = useCallback((u, nuevo) => {
    setAviso(''); setUsuario(u)
    navigate('/biblioteca', { replace: true })
    toast(nuevo ? `¡Bienvenido, ${u.nombre}! Tu biblioteca está lista.` : `Hola de nuevo, ${u.nombre}.`)
  }, [navigate])

  const salir = useCallback(() => { api.cerrarSesion(); setUsuario(null); navigate('/login', { replace: true }) }, [navigate])

  // 401: la sesión venció y no se pudo renovar. Otros errores se muestran como aviso.
  const manejarError = useCallback((e) => {
    if (e.status === 401) { api.cerrarSesion(); setUsuario(null); setAviso('Tu sesión venció. Vuelve a iniciar sesión.'); navigate('/login', { replace: true }) }
    else toast(typeof e.data === 'string' ? e.data : 'Algo salió mal. Intenta de nuevo.', 'warn')
  }, [navigate])

  const valor = useMemo(() => ({ usuario, aviso, entrar, salir, manejarError }), [usuario, aviso, entrar, salir, manejarError])
  return <Sesion.Provider value={valor}>{children}</Sesion.Provider>
}
