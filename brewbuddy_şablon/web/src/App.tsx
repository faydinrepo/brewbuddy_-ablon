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
function rozetStili(kaynakTuru: string, tema: 'karanlik' | 'aydinlik') {
  const isDark = tema === 'karanlik'
  switch (kaynakTuru.toLowerCase()) {
    case 'kilavuz':
      return {
        bg: isDark ? 'rgba(59, 130, 246, 0.15)' : 'rgba(37, 99, 235, 0.12)',
        color: isDark ? '#60a5fa' : '#1d4ed8',
        border: isDark ? 'rgba(59, 130, 246, 0.3)' : 'rgba(37, 99, 235, 0.25)'
      } // Mavi
    case 'sss':
      return {
        bg: isDark ? 'rgba(34, 197, 94, 0.15)' : 'rgba(22, 163, 74, 0.12)',
        color: isDark ? '#4ade80' : '#15803d',
        border: isDark ? 'rgba(34, 197, 94, 0.3)' : 'rgba(22, 163, 74, 0.25)'
      } // Yeşil
    case 'urun':
      return {
        bg: isDark ? 'rgba(168, 85, 247, 0.15)' : 'rgba(147, 51, 234, 0.12)',
        color: isDark ? '#c084fc' : '#7e22ce',
        border: isDark ? 'rgba(168, 85, 247, 0.3)' : 'rgba(147, 51, 234, 0.25)'
      } // Mor
    case 'yorumlar':
      return {
        bg: isDark ? 'rgba(249, 115, 22, 0.15)' : 'rgba(234, 88, 12, 0.12)',
        color: isDark ? '#fb923c' : '#c2410c',
        border: isDark ? 'rgba(249, 115, 22, 0.3)' : 'rgba(234, 88, 12, 0.25)'
      } // Turuncu
    default:
      return {
        bg: isDark ? 'rgba(148, 163, 184, 0.15)' : 'rgba(100, 116, 139, 0.12)',
        color: isDark ? '#cbd5e1' : '#475569',
        border: isDark ? 'rgba(148, 163, 184, 0.3)' : 'rgba(100, 116, 139, 0.25)'
      } // Gri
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
  const [tema, setTema] = useState<'karanlik' | 'aydinlik'>('karanlik')

  // Referanslar
  const timerRef = useRef<number | null>(null)
  const hataTimerRef = useRef<number | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const mainRef = useRef<HTMLElement>(null)

  // Sayfa açılışında sağlık kontrolü, localStorage'dan session ve tema okuma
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

    const kayitliTema = localStorage.getItem('brewbuddy_tema') as 'karanlik' | 'aydinlik' | null
    if (kayitliTema) {
      setTema(kayitliTema)
    }

    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
      if (hataTimerRef.current) clearTimeout(hataTimerRef.current)
    }
  }, [])

  // Tema değiştiğinde body arka planını ayarla
  useEffect(() => {
    if (tema === 'aydinlik') {
      document.body.style.background = 'linear-gradient(135deg, #f5f0eb 0%, #e6ded6 50%, #f5f0eb 100%)'
      document.body.style.color = '#292524'
    } else {
      document.body.style.background = 'linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%)'
      document.body.style.color = '#f8fafc'
    }
    localStorage.setItem('brewbuddy_tema', tema)
  }, [tema])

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

  const isDark = tema === 'karanlik'

  return (
    <div
      style={{
        maxWidth: '900px',
        margin: '0 auto',
        padding: '16px 20px',
        height: '100vh',
        display: 'flex',
        flexDirection: 'column',
        gap: '14px',
        position: 'relative'
      }}
    >
      {/* Sayfa Ekranının Sağ Üstünde Bağımsız Gece/Gündüz Tema Butonu (☀️ / 🌙) */}
      <button
        onClick={() => setTema((prev) => (prev === 'karanlik' ? 'aydinlik' : 'karanlik'))}
        title={isDark ? 'Gündüz Moduna Geç (Krem/Latte)' : 'Gece Moduna Geç (Koyu Gece)'}
        style={{
          position: 'fixed',
          top: '16px',
          right: '24px',
          zIndex: 1000,
          padding: '10px 14px',
          borderRadius: '12px',
          border: isDark ? '1px solid rgba(255, 255, 255, 0.2)' : '1px solid rgba(217, 119, 6, 0.3)',
          backgroundColor: isDark ? 'rgba(30, 41, 59, 0.9)' : 'rgba(255, 255, 255, 0.95)',
          backdropFilter: 'blur(12px)',
          color: isDark ? '#f59e0b' : '#d97706',
          fontSize: '18px',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          boxShadow: isDark ? '0 6px 20px rgba(0,0,0,0.4)' : '0 6px 20px rgba(180,83,9,0.15)',
          transition: 'all 0.2s ease'
        }}
      >
        <span>{isDark ? '☀️' : '🌙'}</span>
        <span style={{ fontSize: '12px', fontWeight: '700' }}>
          {isDark ? 'Gündüz' : 'Gece'}
        </span>
      </button>

      {/* Header - Glassmorphic Header */}
      <header
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '14px 20px',
          backgroundColor: isDark ? 'rgba(30, 41, 59, 0.75)' : 'rgba(255, 255, 255, 0.85)',
          backdropFilter: 'blur(16px)',
          WebkitBackdropFilter: 'blur(16px)',
          border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : '1px solid rgba(217, 119, 6, 0.2)',
          borderRadius: '16px',
          boxShadow: isDark ? '0 8px 32px rgba(0, 0, 0, 0.25)' : '0 8px 32px rgba(180, 83, 9, 0.1)'
        }}
      >
        {/* Logo & Başlık (Perde/Maske Sorunu Çözüldü: Net Düz Renkler) */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div
            style={{
              fontSize: '24px',
              background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
              width: '40px',
              height: '40px',
              borderRadius: '10px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(245, 158, 11, 0.3)'
            }}
          >
            ☕
          </div>
          <div>
            <h1
              style={{
                fontFamily: "'Outfit', sans-serif",
                fontSize: '20px',
                fontWeight: '700',
                color: isDark ? '#ffffff' : '#431407'
              }}
            >
              BrewBuddy AI
            </h1>
            <span style={{ fontSize: '11px', color: isDark ? '#94a3b8' : '#78350f', display: 'block' }}>
              Kahve Makinesi Asistanı
            </span>
          </div>
        </div>

        {/* Sağ Taraf: Dropdown, Sıfırla & Sağlık Göstergesi */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          {/* Kaynak Filtresi Dropdown */}
          <select
            value={seciliKaynak}
            onChange={(e) => setSeciliKaynak(e.target.value)}
            disabled={bekliyor}
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.15)' : '1px solid rgba(217, 119, 6, 0.3)',
              fontSize: '13px',
              backgroundColor: isDark ? 'rgba(15, 23, 42, 0.8)' : '#ffffff',
              color: isDark ? '#f8fafc' : '#292524',
              outline: 'none',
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
              padding: '8px 14px',
              backgroundColor: isDark ? 'rgba(239, 68, 68, 0.15)' : 'rgba(239, 68, 68, 0.12)',
              color: isDark ? '#f87171' : '#dc2626',
              border: isDark ? '1px solid rgba(239, 68, 68, 0.3)' : '1px solid rgba(239, 68, 68, 0.25)',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: '600',
              cursor: bekliyor ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s'
            }}
          >
            Sıfırla
          </button>

          {/* Canlı Sağlık Göstergesi */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: isDark ? 'rgba(15, 23, 42, 0.6)' : 'rgba(255, 255, 255, 0.7)',
              padding: '6px 12px',
              borderRadius: '20px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(217, 119, 6, 0.2)'
            }}
          >
            <span
              className={saglik === 'ok' ? 'status-pulse-ok' : saglik === 'baglanti_yok' ? 'status-pulse-error' : ''}
              style={{
                width: '10px',
                height: '10px',
                borderRadius: '50%',
                backgroundColor: saglik === 'ok' ? '#22c55e' : saglik === 'baglanti_yok' ? '#ef4444' : '#f59e0b',
                display: 'inline-block'
              }}
            />
            <span style={{ fontSize: '12px', fontWeight: '600', color: saglik === 'ok' ? (isDark ? '#4ade80' : '#16a34a') : '#ef4444' }}>
              {saglik === 'ok' ? 'canlı' : saglik === 'baglanti_yok' ? 'bağlantı yok' : 'kontrol ediliyor'}
            </span>
          </div>
        </div>
      </header>

      {/* Kırmızı Hata Barı (Banner) */}
      {hata && (
        <div
          style={{
            backgroundColor: 'rgba(239, 68, 68, 0.95)',
            backdropFilter: 'blur(10px)',
            color: '#ffffff',
            padding: '12px 18px',
            borderRadius: '12px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            fontSize: '14px',
            fontWeight: '600',
            border: '1px solid rgba(255, 255, 255, 0.2)',
            boxShadow: '0 8px 24px rgba(239, 68, 68, 0.4)'
          }}
        >
          <span>⚠️ {hata}</span>
          <button
            onClick={() => setHata(null)}
            style={{
              backgroundColor: 'transparent',
              color: '#ffffff',
              border: 'none',
              fontSize: '18px',
              cursor: 'pointer',
              marginLeft: '12px'
            }}
          >
            ✕
          </button>
        </div>
      )}

      {/* Mesaj Listesi - Main Chat Container */}
      <main
        ref={mainRef}
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '16px 8px',
          display: 'flex',
          flexDirection: 'column',
          gap: '20px'
        }}
      >
        {mesajlar.length === 0 ? (
          <div
            style={{
              margin: 'auto',
              textAlign: 'center',
              padding: '40px 20px',
              backgroundColor: isDark ? 'rgba(30, 41, 59, 0.4)' : 'rgba(255, 255, 255, 0.7)',
              borderRadius: '20px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.05)' : '1px solid rgba(217, 119, 6, 0.15)',
              boxShadow: isDark ? 'none' : '0 8px 24px rgba(180, 83, 9, 0.06)',
              maxWidth: '450px'
            }}
          >
            <div style={{ fontSize: '42px', marginBottom: '12px' }}>☕</div>
            <h3 style={{ fontFamily: "'Outfit', sans-serif", fontSize: '18px', fontWeight: '600', color: isDark ? '#f1f5f9' : '#451a03', marginBottom: '8px' }}>
              BrewBuddy'ye Hoş Geldiniz!
            </h3>
            <p style={{ fontSize: '13px', color: isDark ? '#94a3b8' : '#78350f', lineHeight: '1.6' }}>
              Kahve makineniz, temizlik adımları veya arıza kodları hakkında merak ettiğiniz her şeyi sorabilirsiniz.
            </p>
          </div>
        ) : (
          mesajlar.map((m, idx) => (
            <div
              key={idx}
              style={{
                alignSelf: m.rol === 'kullanici' ? 'flex-end' : 'flex-start',
                maxWidth: '82%',
                display: 'flex',
                flexDirection: 'column',
                gap: '8px'
              }}
            >
              {/* Mesaj Balonu */}
              <div
                style={{
                  backgroundColor:
                    m.rol === 'kullanici'
                      ? isDark
                        ? 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)'
                        : 'linear-gradient(135deg, #d97706 0%, #b45309 100%)'
                      : isDark
                      ? 'rgba(30, 41, 59, 0.85)'
                      : '#ffffff',
                  background:
                    m.rol === 'kullanici'
                      ? isDark
                        ? 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)'
                        : 'linear-gradient(135deg, #d97706 0%, #b45309 100%)'
                      : isDark
                      ? 'rgba(30, 41, 59, 0.85)'
                      : '#ffffff',
                  color: m.rol === 'kullanici' ? '#ffffff' : isDark ? '#f1f5f9' : '#1c1917',
                  padding: '14px 18px',
                  borderRadius: m.rol === 'kullanici' ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
                  lineHeight: '1.6',
                  fontSize: '14.5px',
                  whiteSpace: 'pre-wrap',
                  border: m.rol === 'kullanici' ? 'none' : isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(217, 119, 6, 0.2)',
                  boxShadow:
                    m.rol === 'kullanici'
                      ? isDark
                        ? '0 4px 14px rgba(37, 99, 235, 0.35)'
                        : '0 4px 14px rgba(217, 119, 6, 0.35)'
                      : isDark
                      ? '0 4px 16px rgba(0, 0, 0, 0.25)'
                      : '0 4px 16px rgba(180, 83, 9, 0.08)'
                }}
              >
                {m.metin || (m.rol === 'asistan' ? '✨ Düşünüyor...' : '')}
              </div>

              {/* Kaynak Kartları (Asistan Yanıtlarında) */}
              {m.rol === 'asistan' && m.kaynaklar && m.kaynaklar.length > 0 && (
                <div style={{ marginTop: '4px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  <span style={{ fontSize: '11px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', letterSpacing: '0.5px' }}>
                    REFERANS ALINAN KAYNAKLAR:
                  </span>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {m.kaynaklar.map((k, kIdx) => {
                      const st = rozetStili(k.kaynak, tema)
                      return (
                        <div
                          key={kIdx}
                          style={{
                            backgroundColor: isDark ? 'rgba(15, 23, 42, 0.7)' : 'rgba(255, 255, 255, 0.9)',
                            border: `1px solid ${st.border}`,
                            borderRadius: '10px',
                            padding: '10px 12px',
                            fontSize: '12px',
                            display: 'flex',
                            flexDirection: 'column',
                            gap: '6px'
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span
                              style={{
                                backgroundColor: st.bg,
                                color: st.color,
                                border: `1px solid ${st.border}`,
                                padding: '3px 8px',
                                borderRadius: '6px',
                                fontSize: '10px',
                                fontWeight: '700',
                                textTransform: 'uppercase'
                              }}
                            >
                              {k.kaynak}
                            </span>
                          </div>
                          <span style={{ color: isDark ? '#cbd5e1' : '#44403c', fontStyle: 'italic', lineHeight: '1.4' }}>
                            "{k.parca}"
                          </span>
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </main>

      {/* Input ve Gönder Formu */}
      <footer
        style={{
          paddingTop: '12px',
          borderTop: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid rgba(217, 119, 6, 0.2)'
        }}
      >
        <form onSubmit={handleGonder} style={{ display: 'flex', gap: '10px' }}>
          <input
            ref={inputRef}
            type="text"
            placeholder="Kahve makineniz hakkında bir şey sorun... (Örn: E01 hatası nedir?)"
            value={girdi}
            onChange={(e) => setGirdi(e.target.value)}
            disabled={bekliyor}
            style={{
              flex: 1,
              padding: '14px 18px',
              borderRadius: '12px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.15)' : '1px solid rgba(217, 119, 6, 0.3)',
              backgroundColor: isDark ? 'rgba(30, 41, 59, 0.8)' : '#ffffff',
              color: isDark ? '#f8fafc' : '#292524',
              fontSize: '14.5px',
              outline: 'none'
            }}
          />
          <button
            type="submit"
            disabled={bekliyor || !girdi.trim()}
            style={{
              padding: '14px 24px',
              background:
                bekliyor || !girdi.trim()
                  ? isDark
                    ? 'rgba(148, 163, 184, 0.2)'
                    : 'rgba(217, 119, 6, 0.2)'
                  : 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
              color: bekliyor || !girdi.trim() ? (isDark ? '#94a3b8' : '#a16207') : '#ffffff',
              border: 'none',
              borderRadius: '12px',
              fontSize: '14.5px',
              fontWeight: '600',
              cursor: bekliyor || !girdi.trim() ? 'not-allowed' : 'pointer',
              boxShadow:
                bekliyor || !girdi.trim()
                  ? 'none'
                  : '0 4px 14px rgba(245, 158, 11, 0.4)',
              transition: 'all 0.2s'
            }}
          >
            {bekliyor ? 'Yazıyor...' : 'Gönder 🚀'}
          </button>
        </form>
      </footer>
    </div>
  )
}
