// Invented values, only for the setup examples.
export const toyData = [
  { label: 'A', value: 12 },
  { label: 'B', value: 31 },
  { label: 'C', value: 22 },
  { label: 'D', value: 45 },
  { label: 'E', value: 17 },
]

export const randomToyData = () =>
  toyData.map(({ label }) => ({ label, value: Math.round(5 + Math.random() * 45) }))
