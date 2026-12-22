import { NavLink, Outlet } from 'react-router'
import { visualizations } from '../visualizations/index.js'

export default function Layout() {
  return (
    <>
      <nav>
        <NavLink to="/" end>Dashboard</NavLink>
        {visualizations.map(({ path, title }) => (
          <NavLink key={path} to={`/${path}`}>{title}</NavLink>
        ))}
      </nav>
      <main>
        <Outlet />
      </main>
    </>
  )
}
