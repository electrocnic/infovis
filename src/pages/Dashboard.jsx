import { Link } from 'react-router'
import { visualizations } from '../visualizations/index.js'

export default function Dashboard({ data }) {
  return (
    <>
      <h1>Dashboard</h1>
      <div className="dashboard">
        {visualizations.map(({ path, title, Component }) => (
          <section key={path} className="card">
            <h2><Link to={`/${path}`}>{title}</Link></h2>
            <Component data={data} compact />
          </section>
        ))}
      </div>
    </>
  )
}
