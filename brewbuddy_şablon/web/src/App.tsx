import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { chat, reset } from './api'

type Mesaj = {
  rol: 'kullanici' | 'asistan'
  metin: string
}

// Metindeki ** ve *** işaretlerini temizler, satır başındaki * simgelerini şık mermi (•) işaretine dönüştürür
function metniFormatla(metin: string): string {
  const temizYildiz = metin.replace(/\*\*\*/g, '').replace(/\*\*/g, '')
  return temizYildiz
    .split('\n')
    .map((satir) => {
      const trimmed = satir.trim()
      if (trimmed.startsWith('*')) {
        // Satır başındaki * işaretini kaldırıp yerine • koyar ve fazla boşluğu temizler
        const icerik = trimmed.replace(/^\*+\s*/, '')
        return `• ${icerik}`
      }
      return satir
    })
    .join('\n')
}

export default function App() {
  const [saglik, setSaglik] = useState<'ok' | 'baglanti_yok' | 'yukleniyor'>('yukleniyor')
  const [mesajlar, setMesajlar] = useState<Mesaj[]>([])
  const [girdi, setGirdi] = useState<string>('')
  const [bekliyor, setBekliyor] = useState<boolean>(false)
  const [sessionId, setSessionId] = useState<string | null>(null)

  // Sayfa açılışında sağlık kontrolü ve localStorage'dan session okuma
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

    const kayitliSession = localStorage.getItem('brewbuddy_session')
    if (kayitliSession) {
      setSessionId(kayitliSession)
    }
  }, [])

  const handleGonder = async (e: FormEvent) => {
    e.preventDefault()
    const soruMetni = girdi.trim()
    if (!soruMetni || bekliyor) return

    // 1. Kullanıcı mesajını ekrana ekle ve girdiyi sıfırla
    setMesajlar((prev) => [...prev, { rol: 'kullanici', metin: soruMetni }])
    setGirdi('')
    setBekliyor(true)

    try {
      // 2. API çağrısı at (sessionId ile birlikte)
      const res = await chat(soruMetni, sessionId, null)

      // 3. Dönüşteki session_id'yi kaydet ve state'i güncelle
      if (res.session_id) {
        setSessionId(res.session_id)
        localStorage.setItem('brewbuddy_session', res.session_id)
      }

      // 4. Asistan cevabını ekrana ekle (yıldızlardan temizlenmiş olarak)
      setMesajlar((prev) => [...prev, { rol: 'asistan', metin: metniFormatla(res.cevap) }])
    } catch (error) {
      setMesajlar((prev) => [
        ...prev,
        { rol: 'asistan', metin: 'Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.' },
      ])
    } finally {
      setBekliyor(false)
    }
  }

  const handleSifirla = async () => {
    if (!sessionId) {
      setMesajlar([])
      return
    }
    setBekliyor(true)
    try {
      await reset(sessionId)
    } catch (e) {
      console.error(e)
    } finally {
      localStorage.removeItem('brewbuddy_session')
      setSessionId(null)
      setMesajlar([])
      setBekliyor(false)
    }
  }

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', padding: '20px', fontFamily: 'sans-serif', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #ccc', paddingBottom: '12px' }}>
        <h2>BrewBuddy AI Chat</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <button
            onClick={handleSifirla}
            disabled={bekliyor}
            style={{
              padding: '6px 12px',
              backgroundColor: '#6c757d',
              color: '#fff',
              border: 'none',
              borderRadius: '4px',
              cursor: bekliyor ? 'not-allowed' : 'pointer'
            }}
          >
            Sohbeti Sıfırla
          </button>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span
              style={{
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                backgroundColor: saglik === 'ok' ? '#2e7d32' : saglik === 'baglanti_yok' ? '#d32f2f' : '#ed6c02',
                display: 'inline-block'
              }}
            />
            <span style={{ fontSize: '13px', fontWeight: 'bold' }}>
              {saglik === 'ok' ? 'ok' : saglik === 'baglanti_yok' ? 'bağlantı yok' : 'kontrol ediliyor...'}
            </span>
          </div>
        </div>
      </header>

      {/* Mesaj Listesi */}
      <main style={{ flex: 1, overflowY: 'auto', padding: '16px 0', display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {mesajlar.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#6c757d', marginTop: '40px' }}>
            <p>Henüz mesaj yok. Kahve makineniz hakkında bir soru sorun!</p>
          </div>
        ) : (
          mesajlar.map((m, idx) => (
            <div
              key={idx}
              style={{
                alignSelf: m.rol === 'kullanici' ? 'flex-end' : 'flex-start',
                maxWidth: '75%',
                backgroundColor: m.rol === 'kullanici' ? '#0078d4' : '#e9ecef',
                color: m.rol === 'kullanici' ? '#ffffff' : '#212529',
                padding: '10px 14px',
                borderRadius: '12px',
                lineHeight: '1.5',
                whiteSpace: 'pre-wrap'
              }}
            >
              {m.metin}
            </div>
          ))
        )}
      </main>

      {/* Input ve Gönder Formu */}
      <footer style={{ paddingTop: '12px', borderTop: '1px solid #ccc' }}>
        <form onSubmit={handleGonder} style={{ display: 'flex', gap: '8px' }}>
          <input
            type="text"
            placeholder="Sorunuzu buraya yazın... (Örn: E01 hatası nedir?)"
            value={girdi}
            onChange={(e) => setGirdi(e.target.value)}
            disabled={bekliyor}
            style={{ flex: 1, padding: '10px 14px', borderRadius: '6px', border: '1px solid #ccc', fontSize: '15px' }}
          />
          <button
            type="submit"
            disabled={bekliyor || !girdi.trim()}
            style={{
              padding: '10px 20px',
              backgroundColor: bekliyor || !girdi.trim() ? '#cccccc' : '#0078d4',
              color: '#ffffff',
              border: 'none',
              borderRadius: '6px',
              fontSize: '15px',
              cursor: bekliyor || !girdi.trim() ? 'not-allowed' : 'pointer'
            }}
          >
            {bekliyor ? 'Düşünüyor...' : 'Gönder'}
          </button>
        </form>
      </footer>
    </div>
  )
}
