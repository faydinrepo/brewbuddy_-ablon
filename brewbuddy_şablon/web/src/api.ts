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
  const res = await fetch('/v1/chat', {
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

  if (!res.ok) {
    throw new Error(`HTTP Hata: ${res.status}`)
  }

  return res.json()
}

export async function reset(sessionId: string): Promise<void> {
  const res = await fetch('/v1/reset', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
    }),
  })

  if (!res.ok) {
    throw new Error(`Reset hatası: ${res.status}`)
  }
}
