import { HashRouter, Navigate, Route, Routes } from 'react-router'
import './App.css'
import { useDataset } from './data/useDataset.js'
import Dashboard from './pages/Dashboard.jsx'
import Layout from './pages/Layout.jsx'
import { visualizations } from './visualizations/index.js'

// Hash URLs (/#/visualization-1), because GitHub Pages answers a reload of any other path with 404.
export default function App() {
  const { data, error } = useDataset()
  const status = error ? error.message : data ? null : 'Loading dataset…'

  return (
    <HashRouter>
      <Routes>
        <Route element={<Layout status={status} />}>
          <Route index element={<Dashboard data={data} />} />
          {visualizations.map(({ path, title, Component }) => (
            <Route
              key={path}
              path={path}
              element={
                <>
                  <h1>{title}</h1>
                  <Component data={data} />
                </>
              }
            />
          ))}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </HashRouter>
  )
}
