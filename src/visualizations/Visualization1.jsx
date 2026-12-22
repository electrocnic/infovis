import { max, rollup, scaleBand, scaleLinear } from 'd3'
import { useMemo, useState } from 'react'

const WIDTH = 480
const HEIGHT = 260
const MARGIN = { top: 24, right: 16, bottom: 32, left: 40 }
const INCOME_GROUPS = ['L', 'LM', 'UM', 'H']

// Placeholder: replace with the real visualization.
// Pattern 1: D3 only calculates (scales, ticks), React renders the SVG and owns the state.
export default function Visualization1({ data }) {
  const [active, setActive] = useState(null)

  const { year, bars } = useMemo(() => {
    const year = max(data, (d) => d.year)
    const counts = rollup(
      data.filter((d) => d.year === year),
      (rows) => new Set(rows.map((d) => d.iso3_code)).size,
      (d) => d.income_group,
    )
    return { year, bars: INCOME_GROUPS.map((group) => ({ label: group, value: counts.get(group) ?? 0 })) }
  }, [data])

  const x = scaleBand().domain(INCOME_GROUPS).range([MARGIN.left, WIDTH - MARGIN.right]).padding(0.4)
  const y = scaleLinear()
    .domain([0, max(bars, (d) => d.value)])
    .nice()
    .range([HEIGHT - MARGIN.bottom, MARGIN.top])

  return (
    <figure>
      <figcaption>Number of countries per income group, {year}</figcaption>
      <svg className="chart" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label="Bar chart of countries per income group">
        {y.ticks(5).map((tick) => (
          <g key={tick} transform={`translate(0,${y(tick)})`}>
            <line className="grid" x1={MARGIN.left} x2={WIDTH - MARGIN.right} />
            <text x={MARGIN.left - 8} dy="0.32em" textAnchor="end">{tick}</text>
          </g>
        ))}
        {bars.map((d) => (
          <g key={d.label} onPointerEnter={() => setActive(d.label)} onPointerLeave={() => setActive(null)}>
            <rect
              className="mark"
              x={x(d.label)}
              y={y(d.value)}
              width={x.bandwidth()}
              height={y(0) - y(d.value)}
              opacity={active === null || active === d.label ? 1 : 0.35}
            />
            <text x={x(d.label) + x.bandwidth() / 2} y={HEIGHT - 10} textAnchor="middle">{d.label}</text>
            {active === d.label && (
              <text x={x(d.label) + x.bandwidth() / 2} y={y(d.value) - 6} textAnchor="middle">{d.value}</text>
            )}
          </g>
        ))}
      </svg>
    </figure>
  )
}
