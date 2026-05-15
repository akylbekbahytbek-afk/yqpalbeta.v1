export const Button = ({ children, className = '', variant = 'primary', size = 'md', block = false, ...props }) => {
  const variantClass = variant ? `btn-${variant}` : ''
  const sizeClass = size ? `btn-${size}` : ''
  const blockClass = block ? 'btn-block' : ''
  const classes = `btn ${variantClass} ${sizeClass} ${blockClass} ${className}`.trim()

  return (
    <button className={classes} {...props}>
      {children}
    </button>
  )
}
