import Visualization1 from './Visualization1.jsx'
import Visualization2 from './Visualization2.jsx'
import Visualization3 from './Visualization3.jsx'

// Navigation, routes and dashboard are all built from this list.
// Each component gets the dataset rows as `data`. The dashboard also passes `compact`, so it can render a simplified version of itself.
export const visualizations = [
  { path: 'visualization-1', title: 'Visualization 1', Component: Visualization1 },
  { path: 'visualization-2', title: 'Visualization 2', Component: Visualization2 },
  { path: 'visualization-3', title: 'Visualization 3', Component: Visualization3 },
]
