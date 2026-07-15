const REGIONS = [
  { id: 'ny', label: 'New York', flag: '🇺🇸' },
  { id: 'london', label: 'London', flag: '🇬🇧' },
  { id: 'tokyo', label: 'Tokyo', flag: '🇯🇵' },
  { id: 'frankfurt', label: 'Frankfurt', flag: '🇩🇪' },
]

function CheckIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M5 12.5 10 17.5 19 7.5"
        stroke="currentColor"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

/**
 * Horizontal server region chip picker.
 * @param {{ value: string, onChange: (id: string) => void, regions?: typeof REGIONS }} props
 */
export default function ServerRegionPicker({
  value,
  onChange,
  regions = REGIONS,
}) {
  return (
    <section className="section" aria-labelledby="server-region-label">
      <h2 id="server-region-label" className="section-label">
        Server region
      </h2>
      <div className="region-list" role="listbox" aria-label="Server region">
        {regions.map((region) => {
          const selected = region.id === value
          return (
            <button
              key={region.id}
              type="button"
              role="option"
              aria-selected={selected}
              className={
                selected ? 'region-chip region-chip--selected' : 'region-chip'
              }
              onClick={() => onChange(region.id)}
            >
              <span className="region-chip__flag" aria-hidden="true">
                {region.flag}
              </span>
              <span>{region.label}</span>
              {selected && (
                <span className="region-chip__check" aria-hidden="true">
                  <CheckIcon />
                </span>
              )}
            </button>
          )
        })}
      </div>
    </section>
  )
}
