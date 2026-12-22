import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
// Adds selection.transition(); without this import the production build drops it, because d3 is marked side-effect free.
import 'd3-transition'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
