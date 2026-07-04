"""
BrewBuddy CLI arayüzü
----------------------
TASKS.md T2 görevi: terminalden soru sor, rag.py'deki answer() ile cevap al.

Kullanım:
    python cli.py

Kullanıcı "çık" yazınca program sonlanır.
"""
from rag import answer
while True:
    soru = input("Soru: ")
    if soru.lower() == "çık":
        print("Program sonlandırılıyor...")
        break
    cevap = answer(soru)
    print(f"Cevap: {cevap}")