import { useEffect, useState, useRef } from 'react'
import type { FormEvent } from 'react'
import { chatStream, reset } from './api'
import type { Kaynak } from './api'

type Mesaj = {
  rol: 'kullanici' | 'asistan'
  metin: string
  kaynaklar?: Kaynak[]
}

// Metindeki ** ve *** işaretlerini temizler, satır başındaki * simgelerini şık mermi (•) işaretine dönüştürür
function metniFormatla(metin: string): string {
  const temizYildiz = metin.replace(/\*\*\*/g, '').replace(/\*\*/g, '')
  return temizYildiz
    .split('\n')
    .map((satir) => {
      const trimmed = satir.trim()
      if (trimmed.startsWith('*')) {
        const icerik = trimmed.replace(/^\*+\s*/, '')
        return `• ${icerik}`
      }
      return satir
    })
    .join('\n')
}

// Kaynak türüne göre renkli rozet (badge) rengini belirler
function rozetRengi(kaynakTuru: string): string {
  switch (kaynakTuru.toLowerCase()) {
    case 'kilavuz':
      return '#0078d4' // Mavi
    case 'sss':
      return '#2e7d32' // Yeşil
    case 'urun':
      return '#8e24aa' // Mor
    case 'yorumlar':
      return '#e65100' // Turuncu
    default:
      return '#6c757d' // Gri
  }
}

export default function App() {
  const [saglik, setSaglik] = useState<'ok' | 'baglanti_yok' | 'yukleniyor'>('yukleniyor')
  const [mesajlar, setMesajlar] = useState<Mesaj[]>([])
  const [girdi, setGirdi] = useState<string>('')
  const [bekliyor, setBekliyor] = useState<boolean>(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [seciliKaynak, setSeciliKaynak] = useState<string>('')
  const [hata, setHata] = useState<string | null>(null)

  // Referanslar
  const timerRef = useRef<number | null>(null)
  const hataTimerRef = useRef<number | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const mainRef = useRef<HTMLElement>(null)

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

    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
      if (hataTimerRef.current) clearTimeout(hataTimerRef.current)
    }
  }, [])

  // Yanıt bittiğinde (bekliyor === false olduğunda) imleci otomatik olarak input kutusuna odakla
  useEffect(() => {
    if (!bekliyor) {
      inputRef.current?.focus()
    }
  }, [bekliyor])

  // Mesajlar güncellendikçe / yeni satır geldikçe ekranı otomatik olarak en aşağıya kaydır
  useEffect(() => {
    if (mainRef.current) {
      mainRef.current.scrollTop = mainRef.current.scrollHeight
    }
  }, [mesajlar])

  const hatayiGoster = (mesaj: string) => {
    setHata(mesaj)
    if (hataTimerRef.current) clearTimeout(hataTimerRef.current)
    hataTimerRef.current = window.setTimeout(() => {
      setHata(null)
    }, 5000)
  }

  const handleGonder = async (e: FormEvent) => {
    e.preventDefault()
    const soruMetni = girdi.trim()
    if (!soruMetni || bekliyor) return

    // 1. Yeni soru atıldığında mevcut hata barını temizle
    setHata(null)
    if (hataTimerRef.current) clearTimeout(hataTimerRef.current)

    // Kullanıcı mesajını ve boş asistan balonunu ekrana ekle
    setMesajlar((prev) => [
      ...prev,
      { rol: 'kullanici', metin: soruMetni },
      { rol: 'asistan', metin: '' },
    ])
    setGirdi('')
    setBekliyor(true)

    // Daktilo efekti için değişkenler
    let gelenMetinKuyrugu = ''
    let ekrandakiMetin = ''
    let akisBittiMi = false
    let sonKaynaklar: Kaynak[] = []

    // 2. Akıcı & hızlı zamanlayıcı
    if (timerRef.current) clearInterval(timerRef.current)

    timerRef.current = window.setInterval(() => {
      if (ekrandakiMetin.length < gelenMetinKuyrugu.length) {
        const fark = gelenMetinKuyrugu.length - ekrandakiMetin.length
        const adim = Math.min(8, fark)
        ekrandakiMetin += gelenMetinKuyrugu.slice(ekrandakiMetin.length, ekrandakiMetin.length + adim)

        const formatli = metniFormatla(ekrandakiMetin)
        setMesajlar((prev) => {
          const updated = [...prev]
          const lastIdx = updated.length - 1
          if (lastIdx >= 0 && updated[lastIdx].rol === 'asistan') {
            updated[lastIdx] = { ...updated[lastIdx], metin: formatli }
          }
          return updated
        })
      } else if (akisBittiMi) {
        if (timerRef.current) {
          clearInterval(timerRef.current)
          timerRef.current = null
        }
        setMesajlar((prev) => {
          const updated = [...prev]
          const lastIdx = updated.length - 1
          if (lastIdx >= 0 && updated[lastIdx].rol === 'asistan') {
            updated[lastIdx] = { ...updated[lastIdx], kaynaklar: sonKaynaklar }
          }
          return updated
        })
        setBekliyor(false)
      }
    }, 10)

    // 3. Canlı SSE yayınını başlat
    await chatStream(
      soruMetni,
      sessionId,
      seciliKaynak || null,
      (token) => {
        gelenMetinKuyrugu += token
      },
      (res) => {
        if (res.session_id) {
          setSessionId(res.session_id)
          localStorage.setItem('brewbuddy_session', res.session_id)
        }
        sonKaynaklar = res.kaynaklar || []
        akisBittiMi = true
      },
      (err) => {
        console.error('Streaming hatası:', err)
        if (timerRef.current) clearInterval(timerRef.current)
        
        // Boş kalan son asistan balonunu kaldır
        setMesajlar((prev) => {
          const updated = [...prev]
          const lastIdx = updated.length - 1
          if (lastIdx >= 0 && updated[lastIdx].rol === 'asistan' && !updated[lastIdx].metin) {
            return updated.slice(0, lastIdx)
          }
          return updated
        })

        // Kırmızı Hata Barını Göster
        hatayiGoster(err.message || 'Bir hata oluştu.')
        setBekliyor(false)
      }
    )
  }

  const handleSifirla = async () => {
    if (!sessionId) {
      setMesajlar([])
      return
    }
    setBekliyor(true)
    setHata(null)
    try {
      await reset(sessionId)
    } catch (e: any) {
      hatayiGoster(e.message || 'Reset atılırken hata oluştu.')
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
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          {/* Kaynak Filtresi Dropdown */}
          <select
            value={seciliKaynak}
            onChange={(e) => setSeciliKaynak(e.target.value)}
            disabled={bekliyor}
            style={{
              padding: '6px 10px',
              borderRadius: '4px',
              border: '1px solid #ccc',
              fontSize: '13px',
              backgroundColor: '#fff',
              cursor: 'pointer'
            }}
          >
            <option value="">Tüm Kaynaklar (Hepsi)</option>
            <option value="kilavuz">Kılavuz</option>
            <option value="sss">SSS</option>
            <option value="urun">Ürün Bilgisi</option>
            <option value="yorumlar">Müşteri Yorumları</option>
          </select>

          {/* Sıfırla Butonu */}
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

          {/* Sağlık Göstergesi */}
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

      {/* Kırmızı Hata Barı (Banner) */}
      {hata && (
        <div
          style={{
            backgroundColor: '#d32f2f',
            color: '#ffffff',
            padding: '10px 16px',
            borderRadius: '6px',
            marginTop: '12px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            fontSize: '14px',
            fontWeight: 'bold',
            boxShadow: '0 2px 6px rgba(211, 47, 47, 0.3)'
          }}
        >
          <span>⚠️ {hata}</span>
          <button
            onClick={() => setHata(null)}
            style={{
              backgroundColor: 'transparent',
              color: '#ffffff',
              border: 'none',
              fontSize: '16px',
              cursor: 'pointer',
              marginLeft: '12px'
            }}
          >
            ✕
          </button>
        </div>
      )}

      {/* Mesaj Listesi */}
      <main ref={mainRef} style={{ flex: 1, overflowY: 'auto', padding: '16px 0', display: 'flex', flexDirection: 'column', gap: '16px' }}>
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
                maxWidth: '80%',
                display: 'flex',
                flexDirection: 'column',
                gap: '6px'
              }}
            >
              {/* Mesaj Balonu */}
              <div
                style={{
                  backgroundColor: m.rol === 'kullanici' ? '#0078d4' : '#e9ecef',
                  color: m.rol === 'kullanici' ? '#ffffff' : '#212529',
                  padding: '10px 14px',
                  borderRadius: '12px',
                  lineHeight: '1.5',
                  whiteSpace: 'pre-wrap'
                }}
              >
                {m.metin || (m.rol === 'asistan' ? '...' : '')}
              </div>

              {/* Kaynak Kartları (Sadece asistan cevabında ve kaynak varsa gösterilir) */}
              {m.rol === 'asistan' && m.kaynaklar && m.kaynaklar.length > 0 && (
                <div style={{ marginTop: '4px', display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 'bold', color: '#6c757d', textTransform: 'uppercase' }}>
                    Referans Alınan Kaynaklar:
                  </span>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    {m.kaynaklar.map((k, kIdx) => (
                      <div
                        key={kIdx}
                        style={{
                          backgroundColor: '#ffffff',
                          border: '1px solid #e0e0e0',
                          borderRadius: '6px',
                          padding: '8px 10px',
                          fontSize: '12px',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '4px',
                          boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                          <span
                            style={{
                              backgroundColor: rozetRengi(k.kaynak),
                              color: '#ffffff',
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 'bold',
                              textTransform: 'uppercase'
                            }}
                          >
                            {k.kaynak}
                          </span>
                        </div>
                        <span style={{ color: '#495057', fontStyle: 'italic', lineHeight: '1.3' }}>
                          "{k.parca}"
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </main>

      {/* Input ve Gönder Formu */}
      <footer style={{ paddingTop: '12px', borderTop: '1px solid #ccc' }}>
        <form onSubmit={handleGonder} style={{ display: 'flex', gap: '8px' }}>
          <input
            ref={inputRef}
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
