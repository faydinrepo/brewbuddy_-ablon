# Expo Manuel — FitBuddy Mobil Katmanı

> Sıfırdan çalışan bir Expo uygulamasına kadar pratik el kitabı.
> Araştırma tarihi: **Ağustos 2026** · Hedef: Expo SDK 55+ / Expo Router v6

---

## 0. NEDEN EXPO — 30 saniyelik özet

```
 ┌─────────────────────────────────────────────────────────────┐
 │  Tek kod tabanı  →  iOS · Android · Web                     │
 │  Dosya-tabanlı yönlendirme (Next.js gibi)                   │
 │  Native modül derlemeden kamera/depolama/bildirim           │
 │  %100 OSS · MIT · framework ücretsiz                        │
 │                                                             │
 │  💰 Tek ücretli nokta: EAS BULUT build (~$1-4/build)        │
 │     → `eas build --local` ile TAMAMEN BEDAVA kalınır        │
 └─────────────────────────────────────────────────────────────┘
```

---

## 1. KURULUM

### 1.1 Ön koşullar

```
 ARAÇ            │ SÜRÜM      │ KONTROL
─────────────────┼────────────┼──────────────────────
 Node.js         │ LTS (20/22)│ node -v
 npm             │ 10+        │ npm -v
 Git             │ herhangi   │ git --version
 Expo Go (telefon)│ store'dan │ App Store / Play Store
```

> Android Studio / Xcode **gerekmiyor** — geliştirme boyunca telefonundaki Expo Go uygulaması yeter. Native derleme sadece store'a çıkarken lazım.

### 1.2 Proje oluşturma

```bash
npx create-expo-app@latest mobile
cd mobile
npx expo start
```

SDK 55'ten itibaren varsayılan şablon **Expo Router + tabs layout ile hazır geliyor** — ayrıca kurmaya gerek yok.

Terminalde QR kod çıkar:

```
 ┌──────────────────────────────────────────────────┐
 │  › Metro waiting on exp://192.168.1.42:8081      │
 │                                                  │
 │  ▄▄▄▄▄▄▄ ▄  ▄▄ ▄▄▄▄▄▄▄     📱 Telefonda:        │
 │  █ ▄▄▄ █ ██▄█▀ █ ▄▄▄ █     iOS   → Kamera ile   │
 │  █ ███ █ ▀▄▀▄▀ █ ███ █             QR'ı okut    │
 │  ▀▀▀▀▀▀▀ ▀ ▀ ▀ ▀▀▀▀▀▀▀     Android → Expo Go    │
 │                                     içinden tara │
 │  › Press w │ open web                            │
 │  › Press r │ reload                              │
 └──────────────────────────────────────────────────┘
```

> ⚠️ Telefon ve bilgisayar **aynı Wi-Fi ağında** olmalı. Olmazsa `npx expo start --tunnel`.

### 1.3 FitBuddy bağımlılıkları

```bash
npx expo install expo-router expo-secure-store expo-constants
npm install @tanstack/react-query react-native-sse
```

> `npx expo install` ≠ `npm install`. Expo, SDK sürümüne **uyumlu** paket sürümünü seçer. Native modüller için her zaman `npx expo install` kullan.

---

## 2. DOSYA-TABANLI YÖNLENDİRME (Expo Router)

### 2.1 Temel kural

```
   app/ altındaki HER dosya bir ROTA olur.
   Dosya yolu = URL yolu. Merkezi navigasyon config'i YOK.
```

```
 DOSYA                          │ ROTA                │ AÇIKLAMA
────────────────────────────────┼─────────────────────┼──────────────────
 app/index.tsx                  │ /                   │ ana ekran
 app/ayarlar.tsx                │ /ayarlar            │ düz sayfa
 app/(tabs)/_layout.tsx         │ —                   │ sekme kabuğu
 app/(tabs)/sohbet.tsx          │ /sohbet             │ sekme 1
 app/(tabs)/program.tsx         │ /program            │ sekme 2
 app/onboarding/1-temel.tsx     │ /onboarding/1-temel │ iç içe klasör
 app/hareket/[id].tsx           │ /hareket/42         │ dinamik parametre
 app/_layout.tsx                │ —                   │ kök sarmalayıcı
 app/+not-found.tsx             │ 404                 │ bulunamadı
```

**Özel işaretler:**

```
 (parantez)  → grup. URL'e YANSIMAZ, sadece düzen için.
               app/(tabs)/sohbet.tsx  →  /sohbet   ((tabs) yok)
 [köşeli]    → dinamik segment.  [id] → params.id
 _layout     → o klasörün sarmalayıcısı (kalıcı UI)
 +önek       → özel dosya (+not-found, +html)
```

### 2.2 FitBuddy'nin ağacı

```
 mobile/
 ├── app.json                    ← uygulama adı, ikon, izinler
 ├── app/
 │   ├── _layout.tsx             ← 🌳 KÖK: QueryClient + Auth kontrolü
 │   ├── giris.tsx               ← /giris
 │   │
 │   ├── onboarding/
 │   │   ├── _layout.tsx         ← stack (geri butonu)
 │   │   ├── 1-temel.tsx         ← yaş, cinsiyet, boy, kilo
 │   │   ├── 2-hedef.tsx         ← hedef, gün sayısı, deneyim
 │   │   ├── 3-ekipman.tsx       ← ekipman seçimi
 │   │   └── 4-saglik.tsx        ← 🔒 ilaç, hastalık, RIZA
 │   │
 │   └── (tabs)/
 │       ├── _layout.tsx         ← 📑 sekme çubuğu
 │       ├── sohbet.tsx          ← 💬 SSE + chip + onay kartı
 │       ├── program.tsx         ← 🏋️ set sayacı + dinlenme
 │       ├── beslenme.tsx        ← 🍽️ makro halkası + besin ara
 │       └── ilerleme.tsx        ← 📈 haftalık rapor
 │
 ├── components/
 │   ├── KunyeKarti.tsx          ← kaynak + rozet + 🔄
 │   ├── OnayKarti.tsx           ← ⏸️ interrupt geldiğinde
 │   ├── MakroHalkasi.tsx
 │   └── SetSatiri.tsx
 └── lib/
     ├── api.ts                  ← fetch sarmalayıcı + JWT
     ├── sse.ts                  ← EventSource sarmalayıcı
     └── auth.ts                 ← SecureStore
```

### 2.3 Sekme kabuğu

```tsx
// app/(tabs)/_layout.tsx
import { Tabs } from "expo-router";

export default function TabsLayout() {
  return (
    <Tabs screenOptions={{ headerShown: false }}>
      <Tabs.Screen name="sohbet"   options={{ title: "Sohbet" }} />
      <Tabs.Screen name="program"  options={{ title: "Program" }} />
      <Tabs.Screen name="beslenme" options={{ title: "Beslenme" }} />
      <Tabs.Screen name="ilerleme" options={{ title: "İlerleme" }} />
    </Tabs>
  );
}
```

### 2.4 Kök layout — profil yoksa onboarding'e kilitle

```tsx
// app/_layout.tsx
import { Stack, Redirect } from "expo-router";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useProfil } from "../lib/auth";

const queryClient = new QueryClient();

export default function RootLayout() {
  return (
    <QueryClientProvider client={queryClient}>
      <Kapi />
    </QueryClientProvider>
  );
}

function Kapi() {
  const { data: profil, isLoading } = useProfil();
  if (isLoading) return null;                        // splash
  if (!profil) return <Redirect href="/onboarding/1-temel" />;
  return <Stack screenOptions={{ headerShown: false }} />;
}
```

### 2.5 Gezinme

```tsx
import { router, Link, useLocalSearchParams } from "expo-router";

router.push("/program");            // yığına ekle (geri var)
router.replace("/(tabs)/sohbet");   // değiştir (geri yok)
router.back();

<Link href="/hareket/42">Bench Press</Link>

// app/hareket/[id].tsx içinde:
const { id } = useLocalSearchParams<{ id: string }>();
```

---

## 3. VERİ KATMANI

### 3.1 API sarmalayıcı

```ts
// lib/api.ts
import * as SecureStore from "expo-secure-store";
import Constants from "expo-constants";

const TABAN = Constants.expoConfig?.extra?.apiUrl ?? "http://192.168.1.42:8000";

export async function api<T>(yol: string, secenek: RequestInit = {}): Promise<T> {
  const token = await SecureStore.getItemAsync("jwt");
  const yanit = await fetch(`${TABAN}${yol}`, {
    ...secenek,
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
      ...secenek.headers,
    },
  });
  if (!yanit.ok) throw new Error(`${yanit.status} ${await yanit.text()}`);
  return yanit.json();
}
```

> ⚠️ `localhost` telefonda **telefonun kendisi** demektir. Geliştirmede bilgisayarının LAN IP'sini kullan (`ipconfig` → IPv4).

### 3.2 TanStack Query

```tsx
// app/(tabs)/program.tsx
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";

export default function Program() {
  const qc = useQueryClient();

  const { data: program, isLoading } = useQuery({
    queryKey: ["program", "aktif"],
    queryFn: () => api<Program>("/v1/program/aktif"),
  });

  const logla = useMutation({
    mutationFn: (kayit: SetKaydi) =>
      api("/v1/log/antrenman", { method: "POST", body: JSON.stringify(kayit) }),
    // Why: set işaretleme anlık hissettirmeli — sunucu yanıtı beklenmez.
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rapor"] }),
  });

  if (isLoading) return <Yukleniyor />;
  return <ProgramGorunumu program={program} onSet={logla.mutate} />;
}
```

### 3.3 Güvenli depolama (JWT)

```ts
// lib/auth.ts
import * as SecureStore from "expo-secure-store";

export const tokenKaydet = (t: string) => SecureStore.setItemAsync("jwt", t);
export const tokenAl     = ()          => SecureStore.getItemAsync("jwt");
export const tokenSil    = ()          => SecureStore.deleteItemAsync("jwt");
```

> `SecureStore` iOS Keychain / Android Keystore kullanır. JWT'yi **asla** `AsyncStorage`'a koyma — orası düz metin.

---

## 4. SSE (STREAMING) — ⚠️ EN ÇOK TAKILINAN YER

### 4.1 Sorun

```
 ┌──────────────────────────────────────────────────────────────┐
 │  React Native'de tarayıcının `EventSource` API'si YOK.        │
 │  → react-native-sse gerekli. XMLHttpRequest üstüne kurulu,    │
 │    native modül derlemesi istemiyor.                          │
 └──────────────────────────────────────────────────────────────┘
```

### 4.2 🐛 Bilinen Android tuzağı — mutlaka oku

```
 ┌──────────────────────────────────────────────────────────────┐
 │  Expo'nun Android geliştirme aracı `ExpoRequestCdpInterceptor`│
 │  ağ isteklerini Chrome DevTools'a göstermek için gövdeyi      │
 │  `response.peekBody()` ile okumaya çalışır.                   │
 │                                                              │
 │  SSE gövdesi bir STREAM'dir — peek edilemez.                 │
 │  → Android'de SSE akışı DevTools açıkken TIKANIR.            │
 │                                                              │
 │  🔗 expo/expo#27526                                          │
 │                                                              │
 │  BELİRTİ: iOS ve web'de akış sorunsuz, Android'de mesaj      │
 │           hiç gelmiyor veya bağlantı asılı kalıyor.          │
 │                                                              │
 │  ÇÖZÜM SIRASI:                                               │
 │   1. Android'de ağ denetleyicisini KAPAT                     │
 │      → app.json: EX_DEV_CLIENT_NETWORK_INSPECTOR = false     │
 │   2. Geçmezse: DevTools Network sekmesini kapalı tut         │
 │   3. Production build'de bu sorun YOK (interceptor yalnızca  │
 │      geliştirme aracıdır) — panikleme.                       │
 │                                                              │
 │  ⚠️ Faz 6'da İLK test edilecek şey bu. Android'de SSE'yi     │
 │     doğrulamadan UI'a devam etme.                            │
 └──────────────────────────────────────────────────────────────┘
```

### 4.3 SSE sarmalayıcı

```ts
// lib/sse.ts
import EventSource from "react-native-sse";
import { tokenAl } from "./auth";

type Olay = "durum" | "token" | "kaynak" | "program" | "uyari" | "onay" | "bitti";

export async function sohbetAkisi(
  mesaj: string,
  niyet: string | null,           // chip'ten geldiyse router atlanır
  dinle: (olay: Olay, veri: any) => void,
): Promise<() => void> {
  const token = await tokenAl();
  const es = new EventSource<Olay>(`${TABAN}/v1/sohbet`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`,
               "Content-Type": "application/json" },
    body: JSON.stringify({ mesaj, niyet }),
    pollingInterval: 0,           // Why: otomatik yeniden bağlanmayı kapat.
                                  // Aksi halde akış bitince tekrar istek atar
                                  // ve aynı programı ikinci kez ürettirir.
  });

  (["durum","token","kaynak","program","uyari","onay","bitti"] as Olay[])
    .forEach(ad => es.addEventListener(ad, e =>
      dinle(ad, JSON.parse((e as any).data))));

  es.addEventListener("error", e => dinle("bitti", { hata: e }));

  return () => { es.removeAllEventListeners(); es.close(); };
}
```

### 4.4 Ekranda kullanımı

```tsx
// app/(tabs)/sohbet.tsx
export default function Sohbet() {
  const [metin, setMetin]     = useState("");
  const [kaynaklar, setKay]   = useState<Kanit[]>([]);
  const [onay, setOnay]       = useState<OnayIstegi | null>(null);
  const kapatRef              = useRef<(() => void) | null>(null);

  // Why: ekran kapanırsa akış açık kalmasın — sunucu tarafı boşuna üretir.
  useEffect(() => () => kapatRef.current?.(), []);

  async function gonder(soru: string, niyet: string | null = null) {
    kapatRef.current?.();
    setMetin(""); setKay([]); setOnay(null);
    kapatRef.current = await sohbetAkisi(soru, niyet, (olay, veri) => {
      switch (olay) {
        case "token":   setMetin(m => m + veri.metin); break;
        case "kaynak":  setKay(k => [...k, veri]);     break;
        case "onay":    setOnay(veri);                 break;   // ⏸️ graf durdu
        case "bitti":   kapatRef.current = null;       break;
      }
    });
  }

  return (
    <View>
      <ChipSirasi onSec={n => gonder("", n)} />   {/* router'ı atlar */}
      <Text>{metin}</Text>
      {kaynaklar.map(k => <KunyeKarti key={k.doi} kanit={k} />)}
      {onay && <OnayKarti istek={onay} />}
      <MesajKutusu onGonder={gonder} />
    </View>
  );
}
```

---

## 5. GELİŞTİRME DÖNGÜSÜ

```
 ┌────────────────────────────────────────────────────────────┐
 │  npx expo start                                            │
 │        │                                                   │
 │        ├─► QR okut → Expo Go'da açılır                     │
 │        ├─► kod kaydet → Fast Refresh, anında yansır        │
 │        ├─► `r` → tam yeniden yükle                         │
 │        ├─► `w` → tarayıcıda aç (aynı kod)                  │
 │        └─► `j` → debugger                                  │
 └────────────────────────────────────────────────────────────┘
```

**Ne zaman Expo Go yetmez:**

```
 DURUM                              │ ÇÖZÜM
────────────────────────────────────┼──────────────────────────
 Sadece JS/TSX yazıyorsun           │ ✅ Expo Go yeter
 SDK dışı native kütüphane ekledin  │ ❌ dev client gerekir
 Native ayar değiştirdin (izin vb.) │ ❌ dev client gerekir
 Store'a çıkacaksın                 │ ❌ EAS build gerekir

 dev client:  npx expo run:android   |   npx expo run:ios
```

> FitBuddy MVP'sinde kullanılan her paket (`expo-router`, `expo-secure-store`, `react-native-sse`) Expo Go ile çalışır. **Faz 6 boyunca dev client'a ihtiyaç yok.**

---

## 6. BUILD & DAĞITIM — ücretsiz kalma yolu

```
                    ┌─────────────────────┐
                    │  Store'a çıkacak mı?│
                    └────┬───────────┬────┘
                      HAYIR        EVET
                        │            │
              ┌─────────▼──────┐     ▼
              │ npx expo start │  ┌──────────────────────────┐
              │ + Expo Go      │  │ eas build                │
              │ 💰 0 TL        │  └────┬─────────────────┬───┘
              └────────────────┘       │                 │
                                    --local           bulut
                                       │                 │
                            ╔══════════▼═══════╗  ┌──────▼──────┐
                            ║ 💰 0 TL          ║  │ ~$1-4/build │
                            ║ kendi makinende  ║  │ kuyruk yok  │
                            ║ derler           ║  │ kolay       │
                            ║                  ║  └─────────────┘
                            ║ ⚠️ Android için  ║
                            ║   JDK+SDK,       ║
                            ║   iOS için Mac   ║
                            ╚══════════════════╝
```

```bash
npm install -g eas-cli
eas login
eas build:configure
eas build --platform android --local     # 💰 bedava
```

> **Karar:** MVP boyunca store'a çıkmaya gerek yok — test kullanıcıları Expo Go ile kullanır. Store günü gelince `--local` ile bedava kalınır (Android için JDK + Android SDK kurmak gerekir; iOS için Mac şart).

---

## 7. YAPILANDIRMA — `app.json`

```json
{
  "expo": {
    "name": "FitBuddy",
    "slug": "fitbuddy",
    "scheme": "fitbuddy",
    "version": "1.0.0",
    "orientation": "portrait",
    "userInterfaceStyle": "automatic",
    "plugins": ["expo-router", "expo-secure-store"],
    "extra": {
      "apiUrl": "http://192.168.1.42:8000"
    },
    "android": {
      "package": "com.orkiks.fitbuddy"
    },
    "ios": {
      "bundleIdentifier": "com.orkiks.fitbuddy",
      "supportsTablet": false
    }
  }
}
```

> `scheme` derin bağlantı için zorunlu. `plugins` içinde `expo-router` yoksa yönlendirme çalışmaz.

---

## 8. SIK TAKILINAN 10 NOKTA

```
 #  │ BELİRTİ                      │ SEBEP / ÇÖZÜM
────┼──────────────────────────────┼──────────────────────────────────
  1 │ Telefonda QR açılmıyor       │ Farklı Wi-Fi → --tunnel kullan
  2 │ fetch "Network request       │ localhost yerine LAN IP yaz
    │ failed"                      │ (ipconfig → IPv4)
  3 │ Android'de SSE gelmiyor,     │ 🐛 CdpInterceptor (§4.2)
    │ iOS'ta çalışıyor             │ ağ denetleyicisini kapat
  4 │ SSE bitince istek tekrarlanıp│ pollingInterval: 0 ver
    │ program 2 kez üretiliyor     │
  5 │ npm install sonrası çöküyor  │ npx expo install kullan —
    │                              │ sürüm uyumsuzluğu
  6 │ Rota bulunamıyor             │ app/ altında mı? _layout var mı?
    │                              │ plugins'te expo-router var mı?
  7 │ (tabs) URL'de görünüyor      │ Parantez grubu URL'e yansımaz;
    │                              │ yansıyorsa klasör adı yanlış
  8 │ JWT uygulama kapanınca uçuyor│ SecureStore kullan, state değil
  9 │ Klavye inputu kapatıyor      │ KeyboardAvoidingView sar
 10 │ Ekran değişince akış devam   │ useEffect cleanup'ta close()
    │ ediyor / token yakıyor       │ (§4.4)
```

---

## 9. FAZ 6 KONTROL LİSTESİ

```
 ☐ npx create-expo-app + bağımlılıklar kuruldu
 ☐ app/_layout.tsx: QueryClient + profil kapısı
 ☐ (tabs) 4 sekme açılıyor
 ☐ onboarding 4 adım → POST /v1/profil çalışıyor
 ☐ JWT SecureStore'a yazılıyor, uygulama yeniden açılınca duruyor
 ☐ ⚠️ SSE iOS'ta akıyor
 ☐ ⚠️ SSE ANDROID'de akıyor  ← §4.2 tuzağı burada patlar
 ☐ chip'e basınca niyet doğrudan gidiyor (router atlanıyor)
 ☐ event: onay gelince OnayKarti çıkıyor
 ☐ hareket uzun basınca alternatif listesi (LLM'siz)
 ☐ LLM'i kapat → program görüntüleme, log, besin arama ÇALIŞMAYA
   DEVAM EDİYOR (blueprint §10 degradasyon testi)
```

---

## KAYNAKLAR

- [Expo Router — resmi dokümantasyon](https://docs.expo.dev/versions/latest/sdk/router/)
- [expo-router — npm](https://www.npmjs.com/package/expo-router)
- [Expo Router in React Native: File-Based Navigation Complete Guide 2026 — SharpSkill](https://sharpskill.dev/en/blog/react-native/expo-router-react-native-file-based-navigation-guide)
- [Expo Router Tutorial: File-Based Routing 2026 — React Native Relay](https://reactnativerelay.com/article/complete-guide-expo-router-file-based-routing-react-native-2026)
- [React Native Web + Expo Guide (2026)](https://reactnativerelay.com/article/react-native-web-expo-cross-platform-2026)
- [Expo Router in 2026: File-Based Navigation, Auth & Pitfalls](https://www.agilesoftlabs.com/blog/2026/06/expo-router-file-based-navigation-deep)
- [react-native-sse — GitHub](https://github.com/binaryminds/react-native-sse)
- [react-native-sse — npm](https://www.npmjs.com/package/react-native-sse)
- [🐛 SSE blocked by Expo CdpInterceptor — expo/expo#27526](https://github.com/expo/expo/issues/27526)
- [Implementing Streaming Data with EventSource in React Native — Medium](https://medium.com/@arpitmalik04/implementing-streaming-data-with-eventsource-in-react-native-b649dd71000e)
- [Don't Pay for EAS! EAS Local Build — DEV](https://dev.to/rgomezp/how-to-set-up-an-eas-local-build-on-github-actions-1l0i)
- [Expo Debugging Tools](https://docs.expo.dev/debugging/tools/)
