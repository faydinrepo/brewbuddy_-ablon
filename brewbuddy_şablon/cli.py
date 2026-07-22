"""
BrewBuddy CLI arayüzü
----------------------
docs/tasks/task1.md T2 görevi: terminalden soru sor, rag.py'deki answer() ile cevap al.

Kullanım:
    python cli.py

Kullanıcı "çık" yazınca program sonlanır.
"""
from app.services.rag import answer

gecmis = []

while True:
    soru = input("Soru: ")
    
    # Kullanıcı boş giriş yaparsa (doğrudan Enter'a basarsa) hata almamak için geç
    if not soru.strip():
        continue
        
    if soru.strip().lower() == "çık":
        print("Program sonlandırılıyor...")
        break
    
    res = answer(soru, gecmis=gecmis)
    cevap = res["cevap"]
    gecmis.append((soru, cevap))
    
    print(f"Cevap: {cevap}")
    if res.get("kaynaklar"):
        print("Kaynaklar:")
        for k in res["kaynaklar"]:
            print(f"  — kaynak: {k['kaynak']}")
    print()
