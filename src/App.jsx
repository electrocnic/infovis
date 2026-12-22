import { HashRouter, Navigate, Route, Routes } from 'react-router'
import './App.css'
import Dashboard from './pages/Dashboard.jsx'
import Layout from './pages/Layout.jsx'
import { visualizations } from './visualizations/index.js'

// Hash URLs (/#/visualization-1), because GitHub Pages answers a reload of any other path with 404.
export default function App() {
  return (
    <HashRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Dashboard />} />
          {visualizations.map(({ path, title, Component }) => (
            <Route
              key={path}
              path={path}
              element={
                <>
                  <h1>{title}</h1>
                  <Component />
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
