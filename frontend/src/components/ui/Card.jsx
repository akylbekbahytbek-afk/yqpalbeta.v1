export const Card = ({ children, className = '', compact = false, flat = false }) => {
  const classes = `card ${compact ? 'card-compact' : ''} ${flat ? 'card-flat' : ''} ${className}`.trim()
  return <div className={classes}>{children}</div>
}
