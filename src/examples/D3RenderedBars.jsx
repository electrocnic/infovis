import { axisBottom, axisLeft, scaleBand, scaleLinear, select } from 'd3'
import { useEffect, useRef, useState } from 'react'
import { randomToyData, toyData } from './toyData.js'

const WIDTH = 480
const HEIGHT = 260
const MARGIN = { top: 24, right: 16, bottom: 32, left: 40 }

const x = scaleBand()
  .domain(toyData.map((d) => d.label))
  .range([MARGIN.left, WIDTH - MARGIN.right])
  .padding(0.4)
const y = scaleLinear().domain([0, 50]).range([HEIGHT - MARGIN.bottom, MARGIN.top])

// Pattern 2: React renders only an empty <svg>, D3 owns everything inside it (joins, axes, transitions).
export default function D3RenderedBars({ compact = false }) {
  const svgRef = useRef(null)
  const [data, setData] = useState(toyData)

  // Axes are drawn once; the cleanup keeps StrictMode's double mount from drawing them twice.
  useEffect(() => {
    const svg = select(svgRef.current)
    svg.append('g').attr('transform', `translate(0,${HEIGHT - MARGIN.bottom})`).call(axisBottom(x))
    svg.append('g').attr('transform', `translate(${MARGIN.left},0)`).call(axisLeft(y).ticks(5))
    return () => svg.selectAll('*').remove()
  }, [])

  // Bars are re-joined whenever the data changes.
  useEffect(() => {
    select(svgRef.current)
      .selectAll('rect')
      .data(data, (d) => d.label)
      .join((enter) => {
        const bars = enter
          .append('rect')
          .attr('class', 'mark')
          .attr('x', (d) => x(d.label))
          .attr('width', x.bandwidth())
          .attr('y', y(0))
          .attr('height', 0)
        bars.append('title')
        return bars
      })
      .call((bars) => bars.select('title').text((d) => `${d.label}: ${d.value}`))
      .transition()
      .duration(500)
      .attr('y', (d) => y(d.value))
      .attr('height', (d) => y(0) - y(d.value))
  }, [data])

  return (
    <>
      <svg ref={svgRef} className="chart" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label="Animated bar chart of toy data" />
      {!compact && <button type="button" onClick={() => setData(randomToyData())}>Randomize</button>}
    </>
  )
}
