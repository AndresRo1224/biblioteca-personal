// Punto único de acceso a la API. Con VITE_API_URL definida se usa la API real en Django;
// sin ella, la API simulada en el navegador (modo demostración).
import * as real from './http.js'
import * as simulada from './simulada.js'

export const MODO = import.meta.env.VITE_API_URL ? 'api' : 'demo'
const m = MODO === 'api' ? real : simulada

export const { auth, contenidos, sesion, cerrarSesion, reiniciarDemo, DEMO } = m
export { apiLog, ApiError } from './registro.js'
export const estadoServidor = MODO === 'api' ? real.estadoServidor : async () => null
