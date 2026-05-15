export const Input = ({ label, error, helper, className = '', ...props }) => {
  return (
    <div className="form-group">
      {label && <label className={props.required ? 'required' : ''}>{label}</label>}
      <input className={className} {...props} />
      {helper && !error && <div className="form-group-helper">{helper}</div>}
      {error && <div className="form-group-error">{error}</div>}
    </div>
  )
}
