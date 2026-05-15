import { useTranslation } from 'react-i18next'

export const DataTable = ({ columns, data, loading = false, empty = null }) => {
  const { t } = useTranslation('tables')

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-tertiary)' }}>
        <div>{t('loading')}</div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      empty || (
        <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-tertiary)' }}>
          <p>{t('empty')}</p>
        </div>
      )
    )
  }

  if (process.env.NODE_ENV === 'development') {
    const colIds = columns.map((col, idx) => col.id || col.key || `col-${idx}`)
    const uniqueIds = new Set(colIds)
    if (uniqueIds.size !== colIds.length) {
      console.warn(
        '[DataTable] WARNING: Duplicate column identifiers detected. '
        + 'Each column must have a unique `id` property. '
        + 'Columns: ',
        columns.map((c) => ({ key: c.key, id: c.id, label: c.label })),
      )
    }
  }

  const rowKeyMap = new Map()
  const seenIds = new Set()
  data.forEach((row, idx) => {
    const stableKey = row.id !== undefined ? String(row.id) : String(idx)
    if (seenIds.has(stableKey)) {
      if (process.env.NODE_ENV === 'development') {
        console.warn(`[DataTable] Duplicate row identifier "${stableKey}" at index ${idx}. Using composite key.`)
      }
      rowKeyMap.set(idx, `${stableKey}-${idx}`)
    } else {
      rowKeyMap.set(idx, stableKey)
      seenIds.add(stableKey)
    }
  })

  return (
    <div style={{ overflowX: 'auto', borderRadius: 'var(--radius-lg)' }}>
      <table className="table">
        <thead>
          <tr>
            {columns.map((col, colIdx) => {
              const colId = col.id || col.key
              const headerKey = `header-${colIdx}-${colId}`
              return <th key={headerKey}>{col.label}</th>
            })}
          </tr>
        </thead>
        <tbody>
          {data.map((row, rowIdx) => {
            const rowKey = rowKeyMap.get(rowIdx)
            return (
              <tr key={rowKey}>
                {columns.map((col, colIdx) => {
                  const colId = col.id || col.key
                  const cellKey = `cell-${rowKey}-${colIdx}-${colId}`
                  return <td key={cellKey}>{col.render ? col.render(row[col.key], row) : row[col.key]}</td>
                })}
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
