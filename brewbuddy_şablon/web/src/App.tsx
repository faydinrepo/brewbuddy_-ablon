import { useEffect, useState, useRef } from 'react'
import type { FormEvent } from 'react'
import ReactMarkdown from 'react-markdown'
import { chatStream, reset, fetchSessions, fetchSessionHistory, transcribeAudio, uploadDocument, loginUser, registerUser, getMe, fetchUsers, deleteSession, fetchTelemetry, setAuthToken } from './api'
import type { Kaynak, OturumOzet, Kullanici } from './api'

type Mesaj = {
  rol: 'kullanici' | 'asistan'
  metin: string
  sesliMi?: boolean
  kaynaklar?: Kaynak[]
}

// Metindeki ** ve *** işaretlerini temizler, satır başındaki * simgelerini şık mermi (•) işaretine dönüştürür
function metniFormatla(metin: string): string {
  const temizYildiz = metin.replace(/\*\*\*/g, '').replace(/\*\*/g, '')
  return temizYildiz
    .split('\n')
    .map((satir) => {
      let trimmed = satir.trim()
      if (trimmed.startsWith('#')) {
        trimmed = trimmed.replace(/^#+\s*/, '')
      }
      if (trimmed.startsWith('*')) {
        const icerik = trimmed.replace(/^\*+\s*/, '')
        return `• ${icerik}`
      }
      return trimmed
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
  
  // Step A: Sol Menü & Sesli Komut State'leri
  const [sidebarAcik, setSidebarAcik] = useState<boolean>(false)
  const [oturumlar, setOturumlar] = useState<OturumOzet[]>([])
  const [silinenId, setSilinenId] = useState<string | null>(null)
  const [dinliyor, setDinliyor] = useState<boolean>(false)
  const [sesSeviyesi, setSesSeviyesi] = useState<number>(0)
  const [sesCozumluyor, setSesCozumluyor] = useState<boolean>(false)
  const [mevcutGirdiSesliMi, setMevcutGirdiSesliMi] = useState<boolean>(false)

  // Step B: Admin Belge Yükleme Modal State'leri
  const [ingestModalAcik, setIngestModalAcik] = useState<boolean>(false)
  const [ingestDosya, setIngestDosya] = useState<File | null>(null)
  const [ingestKaynak, setIngestKaynak] = useState<string>('kilavuz')
  const [ingestYukleniyor, setIngestYukleniyor] = useState<boolean>(false)
  const [ingestMesaj, setIngestMesaj] = useState<string | null>(null)
  const [adminTab, setAdminTab] = useState<'belgeler' | 'kullanicilar' | 'telemetri'>('belgeler')
  const [kullaniciListesi, setKullaniciListesi] = useState<{ id: number; eposta: string; ad: string; olusturuldu: string }[]>([])
  const [telemetriVerisi, setTelemetriVerisi] = useState<{
    toplam_sorgu: number
    ortalama_sure_ms: number
    kayitlar: { id: number; soru: string; zenginlestirilmis_soru: string; kaynak_sayisi: number; sure_ms: number; tarih: string }[]
  }>({ toplam_sorgu: 0, ortalama_sure_ms: 0, kayitlar: [] })

  // Step C: Üyelik & JWT Auth State'leri
  const [kullanici, setKullanici] = useState<Kullanici | null>(null)
  const [authModalAcik, setAuthModalAcik] = useState<boolean>(false)
  const [authMod, setAuthMod] = useState<'login' | 'register'>('login')
  const [authEposta, setAuthEposta] = useState<string>('')
  const [authSifre, setAuthSifre] = useState<string>('')
  const [authAd, setAuthAd] = useState<string>('')
  const [authYukleniyor, setAuthYukleniyor] = useState<boolean>(false)
  const [authHata, setAuthHata] = useState<string | null>(null)

  // Referanslar
  const timerRef = useRef<number | null>(null)
  const hataTimerRef = useRef<number | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const mainRef = useRef<HTMLElement>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioChunksRef = useRef<Blob[]>([])
  const audioContextRef = useRef<AudioContext | null>(null)
  const mediaStreamRef = useRef<MediaStream | null>(null)
  const animFrameRef = useRef<number | null>(null)
  const dinliyorRef = useRef<boolean>(false)

  // Oturum listesini yenile
  const yenileOturumlar = async () => {
    const list = await fetchSessions()
    setOturumlar(list)
  }

  // Sayfa açılışında sağlık kontrolü, kullanıcı girişi, localStorage'dan session ve tema okuma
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

    getMe().then((user) => {
      if (user) setKullanici(user)
    })

    // Sayfa her yenilendiğinde/açıldığında sıfır temiz sohbet ile başla
    localStorage.removeItem('brewbuddy_session')
    setSessionId(null)
    setMesajlar([])

    const kayitliTema = localStorage.getItem('brewbuddy_tema') as 'karanlik' | 'aydinlik' | null
    if (kayitliTema) {
      setTema(kayitliTema)
    }

    yenileOturumlar()

    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
      if (hataTimerRef.current) clearTimeout(hataTimerRef.current)
      sesDinlemeyiDurdur()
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
    }, 10000)
  }

  const handleAuthSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setAuthYukleniyor(true)
    setAuthHata(null)

    try {
      if (authMod === 'login') {
        const res = await loginUser(authEposta, authSifre)
        setKullanici(res.kullanici)
        setAuthModalAcik(false)
      } else {
        const res = await registerUser(authEposta, authSifre, authAd)
        setKullanici(res.kullanici)
        setAuthModalAcik(false)
      }
      setAuthEposta('')
      setAuthSifre('')
      setAuthAd('')
      yenileOturumlar()
    } catch (err: any) {
      setAuthHata(err.message || 'İşlem başarısız.')
    } finally {
      setAuthYukleniyor(false)
    }
  }

  const handleCikisYap = () => {
    setAuthToken(null)
    setKullanici(null)
    setAuthModalAcik(false)
    handleYeniSohbet()
  }

  const sesDinlemeyiDurdur = () => {
    dinliyorRef.current = false
    setDinliyor(false)
    setSesSeviyesi(0)

    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      try { mediaRecorderRef.current.stop() } catch (e) {}
    }
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((track) => track.stop())
      mediaStreamRef.current = null
    }
    if (audioContextRef.current) {
      try { audioContextRef.current.close() } catch (e) {}
      audioContextRef.current = null
    }
    if (animFrameRef.current) {
      cancelAnimationFrame(animFrameRef.current)
      animFrameRef.current = null
    }
  }

  // MediaRecorder + Otomatik Sessizlik Algılama (VAD) + Gemini Transcribe Yöntemi
  const handleSesleDinle = async () => {
    if (dinliyor) {
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop()
      }
      return
    }

    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Tarayıcınız mediaDevices/getUserMedia erişimini kısıtlıyor.')
      }

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      mediaStreamRef.current = stream
      audioChunksRef.current = []

      // 1. Ses Seviyesi VU Meter & Otomatik Sessizlik Algılama
      const audioCtx = new (window.AudioContext || (window as any).webkitAudioContext)()
      audioContextRef.current = audioCtx
      const analyser = audioCtx.createAnalyser()
      analyser.fftSize = 256
      const source = audioCtx.createMediaStreamSource(stream)
      source.connect(analyser)

      const dataArray = new Uint8Array(analyser.frequencyBinCount)
      dinliyorRef.current = true
      setDinliyor(true)

      let sonKonusmaZamani = Date.now()
      let konusmaBasladiMi = false

      const olc = () => {
        if (!dinliyorRef.current) return
        analyser.getByteFrequencyData(dataArray)
        let total = 0
        for (let i = 0; i < dataArray.length; i++) {
          total += dataArray[i]
        }
        const avg = total / dataArray.length
        const sev = Math.min(100, Math.round((avg / 128) * 100))
        setSesSeviyesi(sev)

        // VAD: Kullanıcı konuştuğunda zamanı güncelle, durunca 1.3sn sonra kaydı otomatik bitir
        if (sev > 12) {
          konusmaBasladiMi = true
          sonKonusmaZamani = Date.now()
        } else if (konusmaBasladiMi) {
          if (Date.now() - sonKonusmaZamani > 1300) {
            if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
              mediaRecorderRef.current.stop()
            }
            return
          }
        }

        animFrameRef.current = requestAnimationFrame(olc)
      }
      olc()

      // 2. Hafif & Hızlı Opus Sıkıştırması ile MediaRecorder
      const options: MediaRecorderOptions = { audioBitsPerSecond: 32000 }
      if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
        options.mimeType = 'audio/webm;codecs=opus'
      }

      const mediaRecorder = new MediaRecorder(stream, options)
      mediaRecorderRef.current = mediaRecorder

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          audioChunksRef.current.push(e.data)
        }
      }

      mediaRecorder.onstop = async () => {
        const mimeType = mediaRecorder.mimeType || 'audio/webm'
        const audioBlob = new Blob(audioChunksRef.current, { type: mimeType })
        sesDinlemeyiDurdur()

        if (audioBlob.size > 0) {
          setSesCozumluyor(true)
          try {
            const metin = await transcribeAudio(audioBlob)
            if (metin) {
              setMevcutGirdiSesliMi(true)
              setGirdi((prev) => {
                const temiz = prev.trim()
                return temiz ? `${temiz} ${metin}` : metin
              })
            } else {
              hatayiGoster('Ses anlaşılamadı, lütfen tekrar konuşun.')
            }
          } catch (err: any) {
            console.error('Transcribe hatası:', err)
            hatayiGoster('Ses metne çevrilirken bir hata oluştu.')
          } finally {
            setSesCozumluyor(false)
          }
        }
      }

      mediaRecorder.start()
    } catch (micErr: any) {
      console.error('Mikrofon erişim hatası:', micErr)
      if (micErr.name === 'NotAllowedError' || micErr.name === 'PermissionDeniedError') {
        hatayiGoster('🔒 Mikrofon engelli! Adres çubuğundaki kilit (🔒) simgesinden mikrofon iznini "İzin Ver" yapıp sayfayı yenileyin.')
      } else {
        hatayiGoster(`Mikrofon Hatası: ${micErr.name || micErr.message}`)
      }
      sesDinlemeyiDurdur()
    }
  }

  const handleBelgeYukleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!ingestDosya) return

    setIngestYukleniyor(true)
    setIngestMesaj(null)

    try {
      const res = await uploadDocument(ingestDosya, ingestKaynak)
      setIngestMesaj(`✅ "${res.dosya}" başarıyla yüklendi ve ${res.chunk_sayisi} parçaya bölünüp PGVector + BM25 veritabanına indekslendi!`)
      setIngestDosya(null)
    } catch (err: any) {
      setIngestMesaj(`❌ Hata: ${err.message || 'Belge yüklenemedi.'}`)
    } finally {
      setIngestYukleniyor(false)
    }
  }

  const handleGonder = async (e: FormEvent) => {
    e.preventDefault()
    if (dinliyor) {
      sesDinlemeyiDurdur()
    }

    const soruMetni = girdi.trim()
    if (!soruMetni || bekliyor) return

    const mesajSesliMi = mevcutGirdiSesliMi

    // 1. Yeni soru atıldığında mevcut hata barını temizle
    setHata(null)
    if (hataTimerRef.current) clearTimeout(hataTimerRef.current)

    // Kullanıcı mesajını ve boş asistan balonunu ekrana ekle
    setMesajlar((prev) => [
      ...prev,
      { rol: 'kullanici', metin: soruMetni, sesliMi: mesajSesliMi },
      { rol: 'asistan', metin: '' },
    ])
    setGirdi('')
    setMevcutGirdiSesliMi(false)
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
        yenileOturumlar()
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

  const handleYeniSohbet = () => {
    localStorage.removeItem('brewbuddy_session')
    setSessionId(null)
    setMesajlar([])
    setSidebarAcik(false)
  }

  const handleOturumSec = async (sid: string) => {
    setSessionId(sid)
    localStorage.setItem('brewbuddy_session', sid)
    const his = await fetchSessionHistory(sid)
    setMesajlar(his.map(m => ({ ...m, metin: metniFormatla(m.metin) })))
    setSidebarAcik(false)
  }

  const handleSohbetSil = async (e: React.MouseEvent, sid: string) => {
    e.stopPropagation()
    setSilinenId(sid)
    setTimeout(async () => {
      try {
        await deleteSession(sid)
        if (sessionId === sid) {
          handleYeniSohbet()
        } else {
          yenileOturumlar()
        }
      } catch (err: any) {
        hatayiGoster('Sohbet silinemedi.')
      } finally {
        setSilinenId(null)
      }
    }, 450)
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
      handleYeniSohbet()
      setBekliyor(false)
      yenileOturumlar()
    }
  }

  const isDark = tema === 'karanlik'

  // Konuşmadaki en son asistan mesajının indeksini tespit et
  const sonAsistanIdx = mesajlar.reduce((lastIdx, m, idx) => (m.rol === 'asistan' ? idx : lastIdx), -1)

  return (
    <div
      style={{
        maxWidth: '1150px',
        margin: '0 auto',
        padding: '16px 24px',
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

      {/* Step C: Üyelik & JWT Auth Modalı */}
      {authModalAcik && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            width: '100vw',
            height: '100vh',
            backgroundColor: 'rgba(0,0,0,0.6)',
            backdropFilter: 'blur(8px)',
            zIndex: 2100,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          <div
            style={{
              backgroundColor: isDark ? '#1e293b' : '#ffffff',
              border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
              borderRadius: '20px',
              padding: '24px 28px',
              width: '90%',
              maxWidth: '420px',
              boxShadow: '0 12px 36px rgba(0,0,0,0.4)',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px'
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700', color: isDark ? '#ffffff' : '#431407' }}>
                {kullanici ? '👤 Profil Hesabım' : authMod === 'login' ? '🔑 Kullanıcı Girişi' : '📝 Yeni Kayıt'}
              </h3>
              <button
                onClick={() => { setAuthModalAcik(false); setAuthHata(null); }}
                style={{ border: 'none', background: 'transparent', fontSize: '20px', cursor: 'pointer', color: isDark ? '#94a3b8' : '#78350f' }}
              >
                ✕
              </button>
            </div>

            {kullanici ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                <div style={{ fontSize: '14px', color: isDark ? '#cbd5e1' : '#292524' }}>
                  <strong>Ad Soyad:</strong> {kullanici.ad || 'Kullanıcı'}<br />
                  <strong>E-Posta:</strong> {kullanici.eposta}
                </div>
                <button
                  onClick={handleCikisYap}
                  style={{
                    padding: '12px',
                    borderRadius: '10px',
                    border: 'none',
                    backgroundColor: 'rgba(239, 68, 68, 0.9)',
                    color: '#ffffff',
                    fontWeight: '700',
                    fontSize: '14px',
                    cursor: 'pointer'
                  }}
                >
                  Çıkış Yap
                </button>
              </div>
            ) : (
              <form onSubmit={handleAuthSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                {authMod === 'register' && (
                  <div>
                    <label style={{ fontSize: '12px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', display: 'block', marginBottom: '4px' }}>
                      Adınız:
                    </label>
                    <input
                      type="text"
                      placeholder="Ahmet Yılmaz"
                      value={authAd}
                      onChange={(e) => setAuthAd(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 12px',
                        borderRadius: '8px',
                        border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
                        backgroundColor: isDark ? 'rgba(15,23,42,0.8)' : '#ffffff',
                        color: isDark ? '#ffffff' : '#292524',
                        fontSize: '13.5px'
                      }}
                    />
                  </div>
                )}

                <div>
                  <label style={{ fontSize: '12px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', display: 'block', marginBottom: '4px' }}>
                    E-Posta Adresi:
                  </label>
                  <input
                    type="email"
                    required
                    placeholder="ornek@email.com"
                    value={authEposta}
                    onChange={(e) => setAuthEposta(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 12px',
                      borderRadius: '8px',
                      border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
                      backgroundColor: isDark ? 'rgba(15,23,42,0.8)' : '#ffffff',
                      color: isDark ? '#ffffff' : '#292524',
                      fontSize: '13.5px'
                    }}
                  />
                </div>

                <div>
                  <label style={{ fontSize: '12px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', display: 'block', marginBottom: '4px' }}>
                    Şifre:
                  </label>
                  <input
                    type="password"
                    required
                    placeholder="••••••••"
                    value={authSifre}
                    onChange={(e) => setAuthSifre(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 12px',
                      borderRadius: '8px',
                      border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
                      backgroundColor: isDark ? 'rgba(15,23,42,0.8)' : '#ffffff',
                      color: isDark ? '#ffffff' : '#292524',
                      fontSize: '13.5px'
                    }}
                  />
                </div>

                {authHata && (
                  <div style={{ padding: '8px 12px', borderRadius: '8px', fontSize: '12px', backgroundColor: 'rgba(239, 68, 68, 0.15)', color: '#ef4444', border: '1px solid rgba(239, 68, 68, 0.3)' }}>
                    {authHata}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={authYukleniyor}
                  style={{
                    padding: '12px',
                    borderRadius: '10px',
                    border: 'none',
                    background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                    color: '#ffffff',
                    fontWeight: '700',
                    fontSize: '14px',
                    cursor: authYukleniyor ? 'wait' : 'pointer',
                    boxShadow: '0 4px 12px rgba(245, 158, 11, 0.3)'
                  }}
                >
                  {authYukleniyor ? '⏳ Yükleniyor...' : authMod === 'login' ? 'Giriş Yap 🔑' : 'Kayıt Ol 📝'}
                </button>

                <div style={{ textAlign: 'center', marginTop: '4px' }}>
                  <button
                    type="button"
                    onClick={() => { setAuthMod((prev) => (prev === 'login' ? 'register' : 'login')); setAuthHata(null); }}
                    style={{ border: 'none', background: 'transparent', color: isDark ? '#60a5fa' : '#1d4ed8', fontSize: '12.5px', cursor: 'pointer', textDecoration: 'underline' }}
                  >
                    {authMod === 'login' ? 'Hesabınız yok mu? Hemen Kaydolun' : 'Zaten hesabınız var mı? Giriş Yapın'}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* Step B: Admin Belge Yükleme Modalı */}
      {ingestModalAcik && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            width: '100vw',
            height: '100vh',
            backgroundColor: 'rgba(0,0,0,0.6)',
            backdropFilter: 'blur(8px)',
            zIndex: 2000,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          <div
            style={{
              backgroundColor: isDark ? '#1e293b' : '#ffffff',
              border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
              borderRadius: '20px',
              padding: '24px 28px',
              width: '90%',
              maxWidth: '560px',
              boxShadow: '0 12px 36px rgba(0,0,0,0.4)',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px'
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700', color: isDark ? '#ffffff' : '#431407' }}>
                🛠️ Admin Yönetim Paneli
              </h3>
              <button
                onClick={() => { setIngestModalAcik(false); setIngestMesaj(null); }}
                style={{ border: 'none', background: 'transparent', fontSize: '20px', cursor: 'pointer', color: isDark ? '#94a3b8' : '#78350f' }}
              >
                ✕
              </button>
            </div>

            {/* Admin Panel Sekme Butonları */}
            <div style={{ display: 'flex', gap: '8px', borderBottom: isDark ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(217,119,6,0.2)', paddingBottom: '10px' }}>
              <button
                type="button"
                onClick={() => setAdminTab('belgeler')}
                style={{
                  flex: 1,
                  padding: '8px 12px',
                  borderRadius: '8px',
                  border: 'none',
                  backgroundColor: adminTab === 'belgeler' ? '#2563eb' : 'transparent',
                  color: adminTab === 'belgeler' ? '#ffffff' : isDark ? '#94a3b8' : '#78350f',
                  fontWeight: '700',
                  fontSize: '13px',
                  cursor: 'pointer'
                }}
              >
                📁 Belge Yükle
              </button>
              <button
                type="button"
                onClick={() => {
                  setAdminTab('kullanicilar')
                  fetchUsers().then(setKullaniciListesi)
                }}
                style={{
                  flex: 1,
                  padding: '8px 12px',
                  borderRadius: '8px',
                  border: 'none',
                  backgroundColor: adminTab === 'kullanicilar' ? '#2563eb' : 'transparent',
                  color: adminTab === 'kullanicilar' ? '#ffffff' : isDark ? '#94a3b8' : '#78350f',
                  fontWeight: '700',
                  fontSize: '13px',
                  cursor: 'pointer'
                }}
              >
                👥 Kayıtlı Üyeler ({kullaniciListesi.length})
              </button>
              <button
                type="button"
                onClick={() => {
                  setAdminTab('telemetri')
                  fetchTelemetry().then(setTelemetriVerisi)
                }}
                style={{
                  flex: 1,
                  padding: '8px 12px',
                  borderRadius: '8px',
                  border: 'none',
                  backgroundColor: adminTab === 'telemetri' ? '#2563eb' : 'transparent',
                  color: adminTab === 'telemetri' ? '#ffffff' : isDark ? '#94a3b8' : '#78350f',
                  fontWeight: '700',
                  fontSize: '13px',
                  cursor: 'pointer'
                }}
              >
                📊 AI Telemetri
              </button>
            </div>

            {adminTab === 'belgeler' ? (
              <>
                <p style={{ fontSize: '13px', color: isDark ? '#cbd5e1' : '#57534e', lineHeight: '1.5' }}>
                  PDF veya TXT formatındaki belgeleri sisteme yükleyip anında PGVector ve BM25 veritabanına indeksleyebilirsiniz.
                </p>

                <form onSubmit={handleBelgeYukleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  <div>
                    <label style={{ fontSize: '12px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', display: 'block', marginBottom: '6px' }}>
                      Kaynak Türü:
                    </label>
                    <select
                      value={ingestKaynak}
                      onChange={(e) => setIngestKaynak(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 12px',
                        borderRadius: '8px',
                        border: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)',
                        backgroundColor: isDark ? 'rgba(15,23,42,0.8)' : '#ffffff',
                        color: isDark ? '#ffffff' : '#292524',
                        fontSize: '13.5px'
                      }}
                    >
                      <option value="kilavuz">Kılavuz (Kullanım Rehberi)</option>
                      <option value="sss">SSS (Sıkça Sorulan Sorular)</option>
                      <option value="urun">Ürün Bilgisi</option>
                      <option value="yorumlar">Müşteri Yorumları</option>
                    </select>
                  </div>

                  <div>
                    <label style={{ fontSize: '12px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', display: 'block', marginBottom: '6px' }}>
                      Dosya Seç (.pdf, .txt, .md):
                    </label>
                    <input
                      type="file"
                      accept=".pdf,.txt,.md"
                      onChange={(e) => setIngestDosya(e.target.files?.[0] || null)}
                      style={{
                        width: '100%',
                        padding: '8px',
                        fontSize: '13px',
                        color: isDark ? '#ffffff' : '#292524'
                      }}
                    />
                  </div>

                  {ingestMesaj && (
                    <div
                      style={{
                        padding: '10px 14px',
                        borderRadius: '8px',
                        fontSize: '12.5px',
                        backgroundColor: ingestMesaj.startsWith('✅') ? (isDark ? 'rgba(34,197,94,0.15)' : 'rgba(34,197,94,0.12)') : 'rgba(239,68,68,0.15)',
                        color: ingestMesaj.startsWith('✅') ? '#4ade80' : '#ef4444',
                        border: ingestMesaj.startsWith('✅') ? '1px solid rgba(34,197,94,0.3)' : '1px solid rgba(239,68,68,0.3)'
                      }}
                    >
                      {ingestMesaj}
                    </div>
                  )}

                  <button
                    type="submit"
                    disabled={!ingestDosya || ingestYukleniyor}
                    style={{
                      padding: '12px',
                      borderRadius: '10px',
                      border: 'none',
                      background: ingestDosya && !ingestYukleniyor ? 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)' : 'rgba(148,163,184,0.3)',
                      color: '#ffffff',
                      fontWeight: '700',
                      fontSize: '14px',
                      cursor: ingestDosya && !ingestYukleniyor ? 'pointer' : 'not-allowed',
                      boxShadow: ingestDosya && !ingestYukleniyor ? '0 4px 14px rgba(37,99,235,0.4)' : 'none'
                    }}
                  >
                    {ingestYukleniyor ? '⏳ İndeksleme Yapılıyor...' : 'Veritabanına İndeksle 🚀'}
                  </button>
                </form>
              </>
            ) : adminTab === 'kullanicilar' ? (
              <div style={{ maxHeight: '320px', overflowY: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)', color: isDark ? '#f59e0b' : '#d97706' }}>
                      <th style={{ padding: '8px' }}>#</th>
                      <th style={{ padding: '8px' }}>Ad Soyad</th>
                      <th style={{ padding: '8px' }}>E-Posta</th>
                      <th style={{ padding: '8px' }}>Kayıt Tarihi</th>
                    </tr>
                  </thead>
                  <tbody>
                    {kullaniciListesi.length === 0 ? (
                      <tr>
                        <td colSpan={4} style={{ padding: '16px', textAlign: 'center', color: isDark ? '#94a3b8' : '#78350f' }}>
                          Yükleniyor veya üye yok...
                        </td>
                      </tr>
                    ) : (
                      kullaniciListesi.map((u) => (
                        <tr key={u.id} style={{ borderBottom: isDark ? '1px solid rgba(255,255,255,0.05)' : '1px solid rgba(0,0,0,0.05)' }}>
                          <td style={{ padding: '8px', color: isDark ? '#94a3b8' : '#78350f' }}>{u.id}</td>
                          <td style={{ padding: '8px', color: isDark ? '#ffffff' : '#292524', fontWeight: '600' }}>{u.ad}</td>
                          <td style={{ padding: '8px', color: isDark ? '#cbd5e1' : '#44403c' }}>{u.eposta}</td>
                          <td style={{ padding: '8px', color: isDark ? '#94a3b8' : '#78350f', fontSize: '12px' }}>{u.olusturuldu}</td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div style={{ display: 'flex', gap: '12px' }}>
                  <div style={{ flex: 1, padding: '10px 14px', borderRadius: '10px', backgroundColor: isDark ? 'rgba(37,99,235,0.15)' : 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.3)', textAlign: 'center' }}>
                    <span style={{ fontSize: '11px', color: isDark ? '#94a3b8' : '#78350f', display: 'block' }}>💬 Toplam AI Sorgusu</span>
                    <strong style={{ fontSize: '18px', color: isDark ? '#60a5fa' : '#1d4ed8' }}>{telemetriVerisi.toplam_sorgu}</strong>
                  </div>
                  <div style={{ flex: 1, padding: '10px 14px', borderRadius: '10px', backgroundColor: isDark ? 'rgba(34,197,94,0.15)' : 'rgba(22,163,74,0.1)', border: '1px solid rgba(34,197,94,0.3)', textAlign: 'center' }}>
                    <span style={{ fontSize: '11px', color: isDark ? '#94a3b8' : '#78350f', display: 'block' }}>⏱️ Ort. Yanıt Süresi</span>
                    <strong style={{ fontSize: '18px', color: isDark ? '#4ade80' : '#15803d' }}>{telemetriVerisi.ortalama_sure_ms} ms</strong>
                  </div>
                </div>

                <div style={{ maxHeight: '240px', overflowY: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px', textAlign: 'left' }}>
                    <thead>
                      <tr style={{ borderBottom: isDark ? '1px solid rgba(255,255,255,0.15)' : '1px solid rgba(217,119,6,0.3)', color: isDark ? '#f59e0b' : '#d97706' }}>
                        <th style={{ padding: '6px' }}>Soru</th>
                        <th style={{ padding: '6px' }}>Docs</th>
                        <th style={{ padding: '6px' }}>Süre</th>
                        <th style={{ padding: '6px' }}>Tarih</th>
                      </tr>
                    </thead>
                    <tbody>
                      {telemetriVerisi.kayitlar.length === 0 ? (
                        <tr>
                          <td colSpan={4} style={{ padding: '12px', textAlign: 'center', color: isDark ? '#94a3b8' : '#78350f' }}>
                            Henüz kayıtlı telemetri verisi yok...
                          </td>
                        </tr>
                      ) : (
                        telemetriVerisi.kayitlar.map((t) => (
                          <tr key={t.id} style={{ borderBottom: isDark ? '1px solid rgba(255,255,255,0.05)' : '1px solid rgba(0,0,0,0.05)' }}>
                            <td style={{ padding: '6px', color: isDark ? '#ffffff' : '#292524', fontWeight: '500', maxWidth: '180px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={`Orijinal: ${t.soru}\n✍️ Zenginleştirilmiş: ${t.zenginlestirilmis_soru}`}>
                              {t.soru}
                            </td>
                            <td style={{ padding: '6px', color: t.kaynak_sayisi > 0 ? (isDark ? '#60a5fa' : '#1d4ed8') : (isDark ? '#f87171' : '#dc2626') }}>
                              {t.kaynak_sayisi > 0 ? `${t.kaynak_sayisi} parça` : '0 (Yok)'}
                            </td>
                            <td style={{ padding: '6px', color: isDark ? '#4ade80' : '#15803d', fontWeight: '700' }}>{t.sure_ms} ms</td>
                            <td style={{ padding: '6px', color: isDark ? '#94a3b8' : '#78350f', fontSize: '11px' }}>{t.tarih}</td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Step A: Sol Menü (Sidebar Drawer) */}
      <div
        style={{
          position: 'fixed',
          top: 0,
          left: sidebarAcik ? 0 : '-300px',
          width: '280px',
          height: '100vh',
          backgroundColor: isDark ? '#0f172a' : '#f5f0eb',
          borderRight: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : '1px solid rgba(217, 119, 6, 0.2)',
          zIndex: 1100,
          transition: 'left 0.3s ease',
          padding: '20px 16px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
          boxShadow: sidebarAcik ? '4px 0 24px rgba(0,0,0,0.3)' : 'none'
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ fontSize: '16px', fontWeight: '700', color: isDark ? '#ffffff' : '#431407' }}>
            📜 Geçmiş Sohbetler
          </h2>
          <button
            onClick={() => setSidebarAcik(false)}
            style={{ border: 'none', background: 'transparent', fontSize: '18px', cursor: 'pointer', color: isDark ? '#94a3b8' : '#78350f' }}
          >
            ✕
          </button>
        </div>

        {/* + Yeni Sohbet Butonu */}
        <button
          onClick={handleYeniSohbet}
          style={{
            padding: '12px',
            borderRadius: '10px',
            border: 'none',
            background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
            color: '#ffffff',
            fontWeight: '700',
            fontSize: '14px',
            cursor: 'pointer',
            boxShadow: '0 4px 12px rgba(245, 158, 11, 0.3)'
          }}
        >
          + Yeni Sohbet
        </button>

        {/* Oturum Listesi */}
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {oturumlar.length === 0 ? (
            <span style={{ fontSize: '12px', color: isDark ? '#94a3b8' : '#78350f', textAlign: 'center', marginTop: '20px' }}>
              Henüz kaydedilmiş sohbet yok.
            </span>
          ) : (
            oturumlar.map((o) => (
              <div
                key={o.session_id}
                className={silinenId === o.session_id ? 'dust-disintegrate' : ''}
                onClick={() => handleOturumSec(o.session_id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '10px 12px',
                  borderRadius: '10px',
                  backgroundColor: o.session_id === sessionId ? (isDark ? 'rgba(245, 158, 11, 0.2)' : 'rgba(217, 119, 6, 0.15)') : (isDark ? 'rgba(30, 41, 59, 0.6)' : '#ffffff'),
                  border: o.session_id === sessionId ? '1px solid #f59e0b' : '1px solid transparent',
                  cursor: 'pointer',
                  fontSize: '13px',
                  color: isDark ? '#f1f5f9' : '#292524'
                }}
              >
                <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', flex: 1 }}>
                  💬 {o.baslik}
                </span>
                <button
                  onClick={(e) => handleSohbetSil(e, o.session_id)}
                  title="Bu Sohbeti Sil"
                  style={{
                    border: 'none',
                    background: 'transparent',
                    color: isDark ? '#f87171' : '#dc2626',
                    fontSize: '14px',
                    cursor: 'pointer',
                    padding: '2px 6px',
                    marginLeft: '6px',
                    borderRadius: '4px'
                  }}
                >
                  🗑️
                </button>
              </div>
            ))
          )}
        </div>

        {/* 🛠️ Admin Yönetimi Alt Bölümü */}
        <div style={{ borderTop: isDark ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(217,119,6,0.2)', paddingTop: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <span style={{ fontSize: '11px', fontWeight: '700', color: isDark ? '#94a3b8' : '#78350f', letterSpacing: '0.5px' }}>
            🛠️ ADMİN YÖNETİMİ
          </span>
          <button
            onClick={() => { setAdminTab('belgeler'); setIngestModalAcik(true); setSidebarAcik(false); }}
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: isDark ? '1px solid rgba(59, 130, 246, 0.3)' : '1px solid rgba(37, 99, 235, 0.25)',
              backgroundColor: isDark ? 'rgba(59, 130, 246, 0.15)' : 'rgba(37, 99, 235, 0.12)',
              color: isDark ? '#60a5fa' : '#1d4ed8',
              fontSize: '12.5px',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            📁 Belge Yükle
          </button>
          <button
            onClick={() => {
              setAdminTab('kullanicilar')
              fetchUsers().then(setKullaniciListesi)
              setIngestModalAcik(true)
              setSidebarAcik(false)
            }}
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: isDark ? '1px solid rgba(34, 197, 94, 0.3)' : '1px solid rgba(22, 163, 74, 0.25)',
              backgroundColor: isDark ? 'rgba(34, 197, 94, 0.15)' : 'rgba(22, 163, 74, 0.12)',
              color: isDark ? '#4ade80' : '#15803d',
              fontSize: '12.5px',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            👥 Kayıtlı Üyeler
          </button>
          <button
            onClick={() => {
              setAdminTab('telemetri')
              fetchTelemetry().then(setTelemetriVerisi)
              setIngestModalAcik(true)
              setSidebarAcik(false)
            }}
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: isDark ? '1px solid rgba(245, 158, 11, 0.3)' : '1px solid rgba(217, 119, 6, 0.25)',
              backgroundColor: isDark ? 'rgba(245, 158, 11, 0.15)' : 'rgba(217, 119, 6, 0.12)',
              color: isDark ? '#f59e0b' : '#d97706',
              fontSize: '12.5px',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            📊 AI Telemetri
          </button>
        </div>
      </div>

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
        {/* Sol Taraf: Sidebar Açma Butonu (☰) + Logo & Başlık */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <button
            onClick={() => setSidebarAcik((prev) => !prev)}
            title="Geçmiş Sohbetler Menüsü"
            style={{
              padding: '8px 12px',
              borderRadius: '8px',
              border: isDark ? '1px solid rgba(255, 255, 255, 0.15)' : '1px solid rgba(217, 119, 6, 0.3)',
              backgroundColor: isDark ? 'rgba(15, 23, 42, 0.8)' : '#ffffff',
              color: isDark ? '#ffffff' : '#431407',
              fontSize: '16px',
              cursor: 'pointer'
            }}
          >
            ☰
          </button>
          <div
            onClick={handleYeniSohbet}
            title="Yeni Sohbet Başlat"
            style={{
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '10px'
            }}
          >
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
        </div>

        {/* Sağ Taraf: Profil/Auth, Belge Yükle, Dropdown, Sıfırla & Sağlık Göstergesi */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          {/* Step C: Üyelik / Profil Butonu 👤 */}
          <button
            onClick={() => setAuthModalAcik(true)}
            title={kullanici ? `Oturum Açan: ${kullanici.eposta}` : 'Giriş Yap veya Kaydol'}
            style={{
              padding: '8px 12px',
              backgroundColor: kullanici ? (isDark ? 'rgba(34,197,94,0.15)' : 'rgba(22,163,74,0.12)') : (isDark ? 'rgba(245,158,11,0.15)' : 'rgba(217,119,6,0.12)'),
              color: kullanici ? (isDark ? '#4ade80' : '#15803d') : (isDark ? '#f59e0b' : '#d97706'),
              border: kullanici ? '1px solid rgba(34,197,94,0.3)' : '1px solid rgba(245,158,11,0.3)',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <span>👤</span>
            <span>{kullanici ? (kullanici.ad || kullanici.eposta.split('@')[0]) : 'Giriş Yap'}</span>
          </button>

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
                      : '0 4px 16px rgba(180, 83, 9, 0.08)',
                  position: 'relative'
                }}
              >
                {m.rol === 'asistan' ? (
                  m.metin ? <ReactMarkdown>{m.metin}</ReactMarkdown> : '✨ Düşünüyor...'
                ) : (
                  <>
                    {m.sesliMi && (
                      <span
                        title="Bu mesaj sesli komut ile gönderildi"
                        style={{
                          marginRight: '6px',
                          fontSize: '13px',
                          opacity: 0.9,
                          display: 'inline-block'
                        }}
                      >
                        🎙️
                      </span>
                    )}
                    {m.metin}
                  </>
                )}
              </div>

              {/* Kaynak Kartları: SADECE sohbetin EN SON Asistan Yanıtında Gösterilir (Önceki turlarda gizlenir) */}
              {m.rol === 'asistan' && m.kaynaklar && m.kaynaklar.length > 0 && idx === sonAsistanIdx && (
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
        <form onSubmit={handleGonder} style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          {/* Step A: Sesle Dinleme Butonu 🎙️ & Canlı Ses Seviyesi (VU Meter) */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <button
              type="button"
              onClick={handleSesleDinle}
              disabled={sesCozumluyor}
              aria-label={dinliyor ? 'Konuşmayı Bitir & Yazıya Çevir' : 'Sesle Yaz (Konuşun)'}
              title={dinliyor ? 'Konuşmayı Bitir & Yazıya Çevir' : 'Sesle Yaz (Konuşun)'}
              style={{
                padding: '14px 16px',
                borderRadius: '12px',
                border: dinliyor ? '1px solid #ef4444' : isDark ? '1px solid rgba(255, 255, 255, 0.15)' : '1px solid rgba(217, 119, 6, 0.3)',
                backgroundColor: dinliyor ? 'rgba(239, 68, 68, 0.9)' : isDark ? 'rgba(30, 41, 59, 0.8)' : '#ffffff',
                color: dinliyor ? '#ffffff' : isDark ? '#f59e0b' : '#d97706',
                fontSize: '16px',
                cursor: sesCozumluyor ? 'wait' : 'pointer',
                boxShadow: dinliyor ? '0 0 14px rgba(239, 68, 68, 0.6)' : 'none',
                transition: 'all 0.2s'
              }}
            >
              {sesCozumluyor ? '⏳' : dinliyor ? '🛑' : '🎙️'}
            </button>

            {/* Canlı Ses Düzeyi Çubuğu (Sesiniz Mikrofona Ulaştıkça Yeşil Dolacak) */}
            {dinliyor && (
              <div
                title={`Ses Seviyeniz: %${sesSeviyesi}`}
                style={{
                  width: '6px',
                  height: '40px',
                  backgroundColor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)',
                  borderRadius: '3px',
                  display: 'flex',
                  alignItems: 'flex-end',
                  overflow: 'hidden'
                }}
              >
                <div
                  style={{
                    width: '100%',
                    height: `${sesSeviyesi}%`,
                    backgroundColor: sesSeviyesi > 15 ? '#22c55e' : '#f59e0b',
                    transition: 'height 0.05s ease'
                  }}
                />
              </div>
            )}
          </div>

          <input
            ref={inputRef}
            type="text"
            aria-label="Soru Giriş Alanı"
            placeholder={
              sesCozumluyor
                ? '⏳ Sesiniz Gemini 2.5 Yapay Zekası Tarafından Metne Çevriliyor...'
                : dinliyor
                ? '🔴 Konuşun... Sustuğunuzda (1.3sn) Otomatik Tamamlanacak!'
                : 'Kahve makineniz hakkında bir şey sorun... (Örn: E01 hatası nedir?)'
            }
            value={girdi}
            onChange={(e) => {
              setGirdi(e.target.value)
              if (!e.target.value) setMevcutGirdiSesliMi(false)
            }}
            disabled={bekliyor || sesCozumluyor}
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
            disabled={bekliyor || sesCozumluyor || !girdi.trim()}
            style={{
              padding: '14px 24px',
              background:
                bekliyor || sesCozumluyor || !girdi.trim()
                  ? isDark
                    ? 'rgba(148, 163, 184, 0.2)'
                    : 'rgba(217, 119, 6, 0.2)'
                  : 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
              color: bekliyor || sesCozumluyor || !girdi.trim() ? (isDark ? '#94a3b8' : '#a16207') : '#ffffff',
              border: 'none',
              borderRadius: '12px',
              fontSize: '14.5px',
              fontWeight: '600',
              cursor: bekliyor || sesCozumluyor || !girdi.trim() ? 'not-allowed' : 'pointer',
              boxShadow:
                bekliyor || sesCozumluyor || !girdi.trim()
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
