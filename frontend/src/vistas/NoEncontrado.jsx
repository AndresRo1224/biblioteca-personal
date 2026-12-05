import { Link } from 'react-router-dom'

export default function NoEncontrado({ mensaje }) {
  return (
    <div className="panel wide center nf">
      <p className="big404">404</p>
      <h2>{mensaje || 'Esta página no existe.'}</h2>
      <p className="muted">Revisa la dirección o vuelve a tu biblioteca.</p>
      <Link className="btn primary sp inl" to="/biblioteca">Ir a mi biblioteca</Link>
    </div>
  )
}
