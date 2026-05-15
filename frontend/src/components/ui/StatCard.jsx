export const StatCard = ({ icon, label, value }) => {
  return (
    <div className="stat-card">
      {icon && <div className="stat-icon">{icon}</div>}
      <div className="stat-content">
        {label && <div className="stat-label">{label}</div>}
        {value !== undefined && <div className="stat-value">{value}</div>}
      </div>
    </div>
  )
}
