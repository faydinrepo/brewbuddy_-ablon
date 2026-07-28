# Workspace Rules

## Sunucu Kodu
Kullanıcı "sunucu kodu" istediğinde HER ZAMAN aşağıdaki tek satırlık tam komutu ver:

```powershell
cd c:\Users\Furkan\Desktop\Python\brewbuddy_şablon\brewbuddy_şablon ; cmd /c "set PATH=C:\Program Files\nodejs;%PATH% & cd web & npm run build" ; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
