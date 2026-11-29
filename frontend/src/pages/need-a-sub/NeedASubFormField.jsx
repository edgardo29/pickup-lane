// A hint sits under the control and describes it, outside the label so the
// control's name stays the label alone. The control then needs `inputId`.
export function NeedASubFormField({ children, className = '', hint = '', inputId = '', label }) {
  if (hint) {
    return (
      <div className={`need-sub-field ${className}`.trim()}>
        <label htmlFor={inputId}>{label}</label>
        {children}
        <small className="need-sub-field__hint" id={`${inputId}-hint`}>{hint}</small>
      </div>
    )
  }

  return (
    <label className={`need-sub-field ${className}`.trim()}>
      <span>{label}</span>
      {children}
    </label>
  )
}
