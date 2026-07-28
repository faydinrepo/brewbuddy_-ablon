export type Kaynak = {
  kaynak: string
  parca: string
}

export type ChatOut = {
  cevap: string
  session_id: string
  kaynaklar: Kaynak[]
}

export type OturumOzet = {
  session_id: string
  baslik: string
  son_erisim: string | null
}

export type Kullanici = {
  id: number
  eposta: string
  ad?: string
}

export function getAuthToken(): string | null {
  return localStorage.getItem('brewbuddy_token')
}

export function setAuthToken(token: string | null) {
  if (token) {
    localStorage.setItem('brewbuddy_token', token)
  } else {
    localStorage.removeItem('brewbuddy_token')
  }
}

function authHeaders(): Record<string, string> {
  const token = getAuthToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export async function loginUser(eposta: string, sifre: string): Promise<{ access_token: string; kullanici: Kullanici }> {
  const res = await fetch('/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ eposta, sifre })
  })

  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail || 'Giriş yapılamadı.')
  }

  const data = await res.json()
  setAuthToken(data.access_token)
  return data
}

export async function registerUser(eposta: string, sifre: string, ad?: string): Promise<{ access_token: string; kullanici: Kullanici }> {
  const res = await fetch('/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ eposta, sifre, ad })
  })

  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail || 'Kayıt olunamadı.')
  }

  const data = await res.json()
  setAuthToken(data.access_token)
  return data
}

export async function fetchUsers(): Promise<{ id: number; eposta: string; ad: string; olusturuldu: string }[]> {
  try {
    const res = await fetch('/v1/auth/users', {
      headers: { ...authHeaders() }
    })
    if (res.ok) {
      return await res.json()
    }
  } catch (e) {
    console.error('Kullanıcılar çekilemedi:', e)
  }
  return []
}

export async function fetchTelemetry(): Promise<{
  toplam_sorgu: number
  ortalama_sure_ms: number
  kayitlar: { id: number; soru: string; zenginlestirilmis_soru: string; kaynak_sayisi: number; sure_ms: number; tarih: string }[]
}> {
  try {
    const res = await fetch('/v1/admin/telemetry', {
      headers: { ...authHeaders() }
    })
    if (res.ok) {
      return await res.json()
    }
  } catch (e) {
    console.error('Telemetri verisi çekilemedi:', e)
  }
  return { toplam_sorgu: 0, ortalama_sure_ms: 0, kayitlar: [] }
}

export async function getMe(): Promise<Kullanici | null> {
  const token = getAuthToken()
  if (!token) return null

  try {
    const res = await fetch('/v1/auth/me', {
      headers: { ...authHeaders() }
    })
    if (res.ok) {
      return await res.json()
    }
  } catch (e) {
    console.error('Kullanıcı bilgisi çekilemedi:', e)
  }
  return null
}

export async function uploadDocument(file: File, kaynak?: string): Promise<{ durum: string; dosya: string; kaynak: string; chunk_sayisi: number }> {
  const formData = new FormData()
  formData.append('file', file)
  if (kaynak) {
    formData.append('kaynak', kaynak)
  }

  const res = await fetch('/v1/admin/ingest', {
    method: 'POST',
    headers: { ...authHeaders() },
    body: formData,
  })

  if (!res.ok) {
    throw new Error('Belge yüklenirken sunucu hatası oluştu.')
  }

  return res.json()
}

export async function transcribeAudio(audioBlob: Blob): Promise<string> {
  const formData = new FormData()
  formData.append('file', audioBlob, 'kayit.webm')

  const res = await fetch('/v1/transcribe', {
    method: 'POST',
    headers: { ...authHeaders() },
    body: formData,
  })

  if (!res.ok) {
    throw new Error('Ses çözümlenemedi.')
  }

  const data = await res.json()
  return data.metin || ''
}

export async function deleteSession(sessionId: string): Promise<void> {
  try {
    const res = await fetch(`/v1/sessions/${sessionId}`, {
      method: 'DELETE',
      headers: { ...authHeaders() }
    })
    if (!res.ok) {
      throw new Error(`Sohbet silinemedi: ${res.status}`)
    }
  } catch (e) {
    console.error('Sohbet silme hatası:', e)
    throw e
  }
}

export async function fetchSessions(): Promise<OturumOzet[]> {
  try {
    const res = await fetch('/v1/sessions', {
      headers: { ...authHeaders() }
    })
    if (res.ok) {
      const data = await res.json()
      return data.oturumlar || []
    }
  } catch (e) {
    console.error('Oturumlar getirilemedi:', e)
  }
  return []
}

export async function fetchSessionHistory(sessionId: string): Promise<{ rol: 'kullanici' | 'asistan'; metin: string; kaynaklar?: Kaynak[] }[]> {
  try {
    const res = await fetch(`/v1/history/${sessionId}`, {
      headers: { ...authHeaders() }
    })
    if (res.ok) {
      const data = await res.json()
      return data.mesajlar || []
    }
  } catch (e) {
    console.error('Oturum detay getirilemedi:', e)
  }
  return []
}

export async function chat(
  soru: string,
  sessionId: string | null = null,
  kaynak: string | null = null
): Promise<ChatOut> {
  let res: Response
  try {
    res = await fetch('/v1/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...authHeaders()
      },
      body: JSON.stringify({
        soru,
        session_id: sessionId,
        kaynak,
      }),
    })
  } catch (e) {
    throw new Error('İnternet bağlantısı koptu veya sunucuya ulaşılamıyor.')
  }

  if (!res.ok) {
    if (res.status === 429) {
      throw new Error('⚠️ Çok fazla istek gönderdiniz! Lütfen bir dakika bekleyip tekrar deneyin.')
    } else if (res.status === 504) {
      throw new Error('Yanıt üretimi zaman aşımına uğradı, lütfen tekrar deneyin.')
    } else if (res.status === 503) {
      throw new Error('Servis geçici olarak servis dışı (veritabanı bağlantısı).')
    } else if (res.status === 502) {
      throw new Error('İnternet bağlantısı koptu veya sunucuya ulaşılamıyor.')
    } else if (res.status === 422) {
      throw new Error('Soru çok uzun veya geçersiz format.')
    } else {
      throw new Error(`Sunucu hatası: ${res.status}`)
    }
  }

  return res.json()
}

export async function reset(sessionId: string): Promise<void> {
  let res: Response
  try {
    res = await fetch('/v1/reset', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...authHeaders()
      },
      body: JSON.stringify({
        session_id: sessionId,
      }),
    })
  } catch (e) {
    throw new Error('İnternet bağlantısı koptu veya sunucuya ulaşılamıyor.')
  }

  if (!res.ok) {
    if (res.status === 503 || res.status === 502) {
      throw new Error('Servis geçici olarak servis dışı.')
    }
    throw new Error(`Reset hatası: ${res.status}`)
  }
}

export async function chatStream(
  soru: string,
  sessionId: string | null,
  kaynak: string | null,
  onChunk: (token: string) => void,
  onDone: (res: { session_id: string; kaynaklar: Kaynak[] }) => void,
  onError: (err: Error) => void
): Promise<void> {
  try {
    let res: Response
    try {
      res = await fetch('/v1/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...authHeaders()
        },
        body: JSON.stringify({
          soru,
          session_id: sessionId,
          kaynak,
        }),
      })
    } catch (netErr) {
      throw new Error('İnternet bağlantısı koptu veya sunucuya ulaşılamıyor.')
    }

    if (!res.ok) {
      if (res.status === 429) {
        throw new Error('⚠️ Çok fazla istek gönderdiniz! Lütfen bir dakika bekleyip tekrar deneyin.')
      } else if (res.status === 504) {
        throw new Error('Yanıt üretimi zaman aşımına uğradı, lütfen tekrar deneyin.')
      } else if (res.status === 503) {
        throw new Error('Servis geçici olarak servis dışı (veritabanı bağlantısı).')
      } else if (res.status === 502) {
        throw new Error('İnternet bağlantısı koptu veya sunucuya ulaşılamıyor.')
      } else if (res.status === 422) {
        throw new Error('Soru çok uzun veya geçersiz format.')
      } else {
        throw new Error(`Sunucu hatası: ${res.status}`)
      }
    }

    if (!res.body) {
      throw new Error('Yanıt akışı (body) okunamadı.')
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const blocks = buffer.split('\n\n')
      buffer = blocks.pop() || ''

      for (const block of blocks) {
        if (!block.trim()) continue
        const lines = block.split('\n')
        let eventType = ''
        let dataStr = ''

        for (const line of lines) {
          if (line.startsWith('event:')) {
            eventType = line.replace('event:', '').trim()
          } else if (line.startsWith('data:')) {
            dataStr = line.replace('data:', '').trim()
          }
        }

        if (dataStr) {
          try {
            const parsed = JSON.parse(dataStr)
            if (eventType === 'token' || parsed.token !== undefined) {
              onChunk(parsed.token)
            } else if (eventType === 'done' || parsed.session_id !== undefined) {
              onDone({
                session_id: parsed.session_id,
                kaynaklar: parsed.kaynaklar || [],
              })
            }
          } catch (e) {
            console.error('SSE parsing hatası:', e)
          }
        }
      }
    }
  } catch (err: any) {
    onError(err)
  }
}
