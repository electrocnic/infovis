import { axisBottom, axisLeft, extent, max, rollups, scaleBand, scaleLinear, select, sum } from 'd3'
import { useEffect, useMemo, useRef, useState } from 'react'

const WIDTH = 480
const HEIGHT = 260
const MARGIN = { top: 24, right: 16, bottom: 32, left: 48 }
const COUNTRY = 'AUT'
const ORIGINS = ['Plant-based', 'Animal-based']

const x = scaleBand().domain(ORIGINS).range([MARGIN.left, WIDTH - MARGIN.right]).padding(0.4)

// Placeholder: replace with the real visualization.
// Pattern 2: React renders only an empty <svg>, D3 owns everything inside it (joins, axes, transitions).
export default function Visualization2({ data, compact = false }) {
  const svgRef = useRef(null)

  const totals = useMemo(
    () =>
      rollups(
        data.filter((d) => d.iso3_code === COUNTRY),
        (rows) => sum(rows, (d) => d.food_supply_kcal_per_capita_day),
        (d) => d.year,
        (d) => d.origin,
      ).flatMap(([year, origins]) => origins.map(([label, value]) => ({ year, label, value }))),
    [data],
  )
  const [firstYear, lastYear] = extent(totals, (d) => d.year)
  const [year, setYear] = useState(lastYear)

  const y = useMemo(
    () =>
      scaleLinear()
        .domain([0, max(totals, (d) => d.value)])
        .nice()
        .range([HEIGHT - MARGIN.bottom, MARGIN.top]),
    [totals],
  )

  // The cleanup keeps StrictMode's double mount from drawing the axes twice.
  useEffect(() => {
    const svg = select(svgRef.current)
    svg.append('g').attr('transform', `translate(0,${HEIGHT - MARGIN.bottom})`).call(axisBottom(x))
    svg.append('g').attr('transform', `translate(${MARGIN.left},0)`).call(axisLeft(y).ticks(5))
    return () => svg.selectAll('*').remove()
  }, [y])

  // Bars are re-joined whenever the year changes.
  useEffect(() => {
    select(svgRef.current)
      .selectAll('rect')
      .data(totals.filter((d) => d.year === year), (d) => d.label)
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
      .call((bars) => bars.select('title').text((d) => `${d.label}: ${Math.round(d.value)} kcal`))
      .transition()
      .duration(500)
      .attr('y', (d) => y(d.value))
      .attr('height', (d) => y(0) - y(d.value))
  }, [totals, year, y])

  return (
    <figure>
      <figcaption>Food supply in Austria, kcal per person per day, {year}</figcaption>
      <svg ref={svgRef} className="chart" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label="Bar chart of plant-based and animal-based food supply in Austria" />
      {!compact && (
        <label>
          Year{' '}
          <input type="range" min={firstYear} max={lastYear} value={year} onChange={(event) => setYear(Number(event.target.value))} />
        </label>
      )}
    </figure>
  )
}
