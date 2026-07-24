import { useEffect, useState } from 'react'

export default function App() {
  const [saglik, setSaglik] = useState<'ok' | 'baglanti_yok' | 'yukleniyor'>('yukleniyor')

  useEffect(() => {
    fetch('/health')
      .then((res) => {
        if (res.ok) {
          setSaglik('ok')
        } else {
          setSaglik('baglanti_yok')
        }
      })
      .catch(() => {
        setSaglik('baglanti_yok')
      })
  }, [])

  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #ccc', paddingBottom: '10px' }}>
        <h2>BrewBuddy AI</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span
            style={{
              width: '12px',
              height: '12px',
              borderRadius: '50%',
              backgroundColor: saglik === 'ok' ? '#2e7d32' : saglik === 'baglanti_yok' ? '#d32f2f' : '#ed6c02',
              display: 'inline-block'
            }}
          />
          <span style={{ fontSize: '14px', fontWeight: 'bold' }}>
            {saglik === 'ok' ? 'ok' : saglik === 'baglanti_yok' ? 'bağlantı yok' : 'kontrol ediliyor...'}
          </span>
        </div>
      </header>
      <main style={{ marginTop: '20px' }}>
        <p>Vite + React + TS Tracer Bullet Hazır.</p>
      </main>
    </div>
  )
}
