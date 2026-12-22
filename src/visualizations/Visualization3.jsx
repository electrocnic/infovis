import { extent, format } from 'd3'
import { useMemo } from 'react'

const formatCount = format(',')
const countDistinct = (data, column) => new Set(data.map((d) => d[column])).size

// Placeholder: replace with the real visualization.
export default function Visualization3({ data, compact = false }) {
  const facts = useMemo(
    () => [
      ['Rows', formatCount(data.length)],
      ['Countries', countDistinct(data, 'iso3_code')],
      ['Years', extent(data, (d) => d.year).join(' to ')],
      ['Food items', countDistinct(data, 'food_item')],
      ['Food groups', countDistinct(data, 'food_group')],
      ['Rows without GDP', formatCount(data.filter((d) => d.gdp_per_capita_ppp === null).length)],
    ],
    [data],
  )

  return (
    <table>
      <caption>Dataset overview</caption>
      <tbody>
        {(compact ? facts.slice(0, 3) : facts).map(([label, value]) => (
          <tr key={label}>
            <th scope="row">{label}</th>
            <td>{value}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
