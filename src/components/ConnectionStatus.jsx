function CheckIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M5 12.5 10 17.5 19 7.5"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

function ClockIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.75" />
      <path
        d="M12 7v5l3.5 2"
        stroke="currentColor"
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

/**
 * Connection status card — primary state for the VPN session.
 * @param {{
 *   connected?: boolean,
 *   ip?: string,
 *   uptime?: string,
 *   onDisconnect?: () => void,
 *   onConnect?: () => void,
 * }} props
 */
export default function ConnectionStatus({
  connected = true,
  ip = '192.168.0.42',
  uptime = '02:14:08',
  onDisconnect,
  onConnect,
}) {
  return (
    <section className="connection-card" aria-label="Connection status">
      <div
        className="connection-card__icon"
        style={
          connected
            ? undefined
            : {
                background: 'radial-gradient(circle at 40% 35%, #fca5a5, #ef4444 55%, #991b1b)',
                boxShadow: '0 0 0 4px rgba(248, 113, 113, 0.15), 0 0 24px rgba(248, 113, 113, 0.35)',
                color: '#450a0a',
              }
        }
      >
        <CheckIcon />
      </div>
      <div className="connection-card__body">
        <p
          className={
            connected
              ? 'connection-card__state'
              : 'connection-card__state connection-card__state--offline'
          }
        >
          {connected ? 'Connected' : 'Disconnected'}
        </p>
        <p className="connection-card__ip">{ip}</p>
        <div className="connection-card__meta">
          <span className="connection-card__meta-label">Uptime</span>
          <span className="connection-card__uptime">
            {uptime}
            <ClockIcon />
          </span>
        </div>
        {connected ? (
          <button
            type="button"
            className="btn btn--secondary connection-card__action"
            onClick={onDisconnect}
          >
            Disconnect
          </button>
        ) : (
          <button
            type="button"
            className="btn btn--secondary connection-card__action"
            onClick={onConnect}
          >
            Connect
          </button>
        )}
      </div>
    </section>
  )
}
