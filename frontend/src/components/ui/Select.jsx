import { useTranslation } from 'react-i18next'

export const Select = ({ label, error, helper, options = [], className = '', ...props }) => {
  const { t } = useTranslation('forms')
  const placeholder = props.placeholder || t('selectOption')

  return (
    <div className="form-group">
      {label && <label className={props.required ? 'required' : ''}>{label}</label>}
      <select className={className} {...props}>
        <option value="">{placeholder}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {helper && !error && <div className="form-group-helper">{helper}</div>}
      {error && <div className="form-group-error">{error}</div>}
    </div>
  )
}
