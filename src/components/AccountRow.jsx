function ChevronIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M9 6l6 6-6 6"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

/**
 * Account summary row.
 * @param {{
 *   initials?: string,
 *   name?: string,
 *   plan?: string,
 *   onClick?: () => void,
 * }} props
 */
export default function AccountRow({
  initials = 'JD',
  name = 'Jordan Lee',
  plan = 'Pro',
  onClick,
}) {
  return (
    <button
      type="button"
      className="account-row"
      onClick={onClick}
      aria-label={`Account: ${name}, ${plan} plan`}
    >
      <span className="account-row__avatar" aria-hidden="true">
        {initials}
      </span>
      <span className="account-row__info">
        <span className="account-row__name">{name}</span>
        <span className="account-row__plan">{plan}</span>
      </span>
      <span className="account-row__chevron">
        <ChevronIcon />
      </span>
    </button>
  )
}
