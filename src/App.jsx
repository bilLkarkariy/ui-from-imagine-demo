import { useState } from 'react'
import ConnectionStatus from './components/ConnectionStatus.jsx'
import ServerRegionPicker from './components/ServerRegionPicker.jsx'
import ToggleRow from './components/ToggleRow.jsx'
import AccountRow from './components/AccountRow.jsx'

export default function App() {
  const [connected, setConnected] = useState(true)
  const [region, setRegion] = useState('london')
  const [killSwitch, setKillSwitch] = useState(true)
  const [secureDns, setSecureDns] = useState(true)

  return (
    <main className="app">
      <div className="panel" role="region" aria-label="VPN Settings">
        <header className="panel-header">
          <h1 className="panel-title">VPN Settings</h1>
          <span
            className={
              connected
                ? 'status-badge'
                : 'status-badge status-badge--offline'
            }
          >
            <span className="status-badge__dot" aria-hidden="true" />
            {connected ? 'Connected' : 'Disconnected'}
          </span>
        </header>

        <ConnectionStatus
          connected={connected}
          ip="192.168.0.42"
          uptime="02:14:08"
          onDisconnect={() => setConnected(false)}
          onConnect={() => setConnected(true)}
        />

        <ServerRegionPicker value={region} onChange={setRegion} />

        <div className="toggle-stack">
          <ToggleRow
            id="kill-switch"
            label="Kill switch"
            helper="Block traffic if VPN drops"
            checked={killSwitch}
            onChange={setKillSwitch}
          />
          <ToggleRow
            id="secure-dns"
            label="Secure DNS"
            helper="Use encrypted DNS over HTTPS"
            checked={secureDns}
            onChange={setSecureDns}
          />
        </div>

        <AccountRow
          initials="JD"
          name="Jordan Lee"
          plan="Pro"
          onClick={() => {
            // TODO: wire to account / billing route
          }}
        />
      </div>
    </main>
  )
}
