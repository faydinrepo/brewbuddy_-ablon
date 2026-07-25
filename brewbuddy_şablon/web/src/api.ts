export type Kaynak = {
  kaynak: string
  parca: string
}

export type ChatOut = {
  cevap: string
  session_id: string
  kaynaklar: Kaynak[]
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
    if (res.status === 504) {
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
      if (res.status === 504) {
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
