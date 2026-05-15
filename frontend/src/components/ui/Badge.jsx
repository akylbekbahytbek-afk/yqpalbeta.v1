export const Badge = ({ children, variant = 'primary' }) => {
  const classes = `badge ${variant ? `badge-${variant}` : ''}`.trim()
  return <span className={classes}>{children}</span>
}
