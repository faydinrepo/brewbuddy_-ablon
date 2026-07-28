import os
from google import genai
from google.genai import types
from app.core.config import settings

def ses_metne_cevir(audio_bytes: bytes, mime_type: str = "audio/webm") -> str:
    client = genai.Client(api_key=settings.google_api_key)
    system_prompt = (
        "Sen son derece hassas bir Türkçe ses çözümleme (Speech-to-Text) asistanısın. "
        "Verilen ses kaydındaki konuşmayı BİREBİR ve AYNEN metne çevir. "
        "ÖNEMLİ: Türkçe soru kalıplarına ve soru eklerine özellikle dikkat et. "
        "(Örneğin: 'sen nesin' ifadesini 'sendesin' şeklinde kelime birleştirme yapma, ayrık ve net soru biçiminde 'sen nesin' olarak yaz). "
        "Günlük samimi ifadeleri de koru ('naber' dendiyse 'naber' yaz). "
        "Sadece ses kaydında konuşulan kelimeleri döndür, açıklama veya tırnak ekleme."
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)],
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.0
        )
    )
    return response.text.strip() if response.text else ""
