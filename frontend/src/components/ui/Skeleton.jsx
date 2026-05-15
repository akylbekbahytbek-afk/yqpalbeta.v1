export const Skeleton = ({ width = '100%', height = '1rem', count = 1, circle = false, className = '' }) => {
  const skeletons = []
  for (let i = 0; i < count; i++) {
    skeletons.push(
      <div
        key={i}
        style={{
          width,
          height,
          borderRadius: circle ? '50%' : 'var(--radius-md)',
          backgroundColor: 'var(--bg-tertiary)',
          marginBottom: i < count - 1 ? '0.5rem' : 0,
          animation: 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        }}
        className={className}
      />
    )
  }
  return <>{skeletons}</>
}

// Add pulse animation to global CSS
const style = document.createElement('style')
style.textContent = `
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
`
document.head.appendChild(style)
