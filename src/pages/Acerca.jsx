import { Link } from '../router.jsx'
import { MODO } from '../api/client.js'

const EQUIPO = [
  ['Manuel Isaac Gómez Galvis', 'Product Owner'],
  ['Gustavo Adolfo Idárraga', 'Scrum Master'],
  ['Andrés Felipe Rangel Ochoa', 'Desarrollador backend'],
  ['Julián Andrés Oñate', 'Desarrollador frontend'],
]
const SPRINTS = [
  ['1', 'Semanas 1–4', 'Planeación y diseño', 'Requerimientos, UML, arquitectura y wireframes.'],
  ['2', 'Semanas 5–8', 'Backend funcional', 'API REST con autenticación sobre MongoDB Atlas.'],
  ['3', 'Semanas 9–12', 'Frontend web', 'Pantallas en React conectadas a la API (producto mínimo viable).'],
  ['4', 'Semanas 13–16', 'Ajustes y lanzamiento', 'Pruebas de carga y seguridad, despliegue y documentación.'],
]

export default function Acerca() {
  return (
    <div className="about">
      <Link className="back" to="/biblioteca">← Volver a mi biblioteca</Link>
      <section className="about-hero">
        <p className="eyebrow">Ingeniería del Software · A194 · Proyecto de clase</p>
        <h1>Aplicación web de biblioteca personal de entretenimiento</h1>
        <p>¿Cómo centralizar y gestionar eficientemente el seguimiento, el progreso y la valoración del contenido de entretenimiento personal mediante una aplicación web?</p>
      </section>
      <div className="about-g">
        <div className="panel">
          <h2>Equipo Scrum</h2>
          <ul className="team">{EQUIPO.map(([n, r]) => <li key={n}><b>{n}</b><span>{r}</span></li>)}</ul>
          <p className="muted small sp">Docente: Edwing Luján González Martínez</p>
        </div>
        <div className="panel">
          <h2>Arquitectura</h2>
          <div className="arch">
            <div><b>Frontend</b><span>React + Vite · Vercel</span></div>
            <i>→</i>
            <div><b>API REST</b><span>Django REST framework · Render</span></div>
            <i>→</i>
            <div><b>Datos</b><span>MongoDB Atlas</span></div>
          </div>
          <p className="muted small sp">Patrones: cliente-servidor y capas; en el código, Singleton, Factory Method, Strategy y Facade. {MODO === 'api' ? 'Esta versión está conectada a la API real.' : 'En modo demostración, la API se simula en el navegador con las mismas rutas y códigos de respuesta.'}</p>
        </div>
      </div>
      <div className="panel">
        <h2>Cuatro Sprints de cuatro semanas</h2>
        <div className="sprints">
          {SPRINTS.map(([n, s, t, d]) => <div key={n} className="sprint"><span className="sn">{n}</span><p className="muted small">{s}</p><b>{t}</b><p className="small">{d}</p></div>)}
        </div>
      </div>
    </div>
  )
}
