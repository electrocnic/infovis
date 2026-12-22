import { NavLink, Outlet } from 'react-router'
import { visualizations } from '../visualizations/index.js'

export default function Layout({ status }) {
  return (
    <>
      <nav>
        <NavLink to="/" end>Dashboard</NavLink>
        {visualizations.map(({ path, title }) => (
          <NavLink key={path} to={`/${path}`}>{title}</NavLink>
        ))}
      </nav>
      <main>
        {status ? <p role="status">{status}</p> : <Outlet />}
      </main>
      <footer>
        Data: <a href="https://www.fao.org/faostat/en/#data/FBS">FAO, FAOSTAT Food Balances</a> and{' '}
        <a href="https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD">World Bank</a> (GDP per capita, income groups), merged and
        filtered by us.
      </footer>
    </>
  )
}
