import { useEffect, useState } from 'react'
import { loadDataset } from './loadDataset.js'

let request // shared, so the file is downloaded and parsed only once

export function useDataset() {
  const [state, setState] = useState({ data: null, error: null })

  useEffect(() => {
    request ??= loadDataset()
    request.then(
      (data) => setState({ data, error: null }),
      (error) => setState({ data: null, error }),
    )
  }, [])

  return state
}
