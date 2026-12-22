import './App.css'
import D3RenderedBars from './examples/D3RenderedBars.jsx'
import ReactRenderedBars from './examples/ReactRenderedBars.jsx'

export default function App() {
  return (
    <main>
      <h1>InfoVis G3</h1>
      <p>Setup examples with invented toy data. They only show how React and D3 work together.</p>
      <section>
        <h2>React renders, D3 calculates</h2>
        <ReactRenderedBars />
      </section>
      <section>
        <h2>D3 renders inside a React ref</h2>
        <D3RenderedBars />
      </section>
    </main>
  )
}
