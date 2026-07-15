/**
 * Light-surface settings toggle row (Kill switch, Secure DNS).
 * @param {{
 *   id: string,
 *   label: string,
 *   helper: string,
 *   checked: boolean,
 *   onChange: (next: boolean) => void,
 * }} props
 */
export default function ToggleRow({ id, label, helper, checked, onChange }) {
  return (
    <button
      type="button"
      className="toggle-row"
      id={id}
      role="switch"
      aria-checked={checked}
      aria-label={`${label}. ${helper}`}
      onClick={() => onChange(!checked)}
    >
      <span className="toggle-row__copy">
        <span className="toggle-row__label">{label}</span>
        <span className="toggle-row__helper">{helper}</span>
      </span>
      <span
        className={checked ? 'switch switch--on' : 'switch'}
        aria-hidden="true"
      >
        <span className="switch__thumb" />
      </span>
    </button>
  )
}
