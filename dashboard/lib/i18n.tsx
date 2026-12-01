"use client";

// All dashboard text in English and Turkish. Language comes from ?lang=tr|en,
// then the last choice (remembered in this browser), then the browser language.

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

import type { DetectorState } from "./types";

export type Lang = "en" | "tr";

const en = {
  locale: "en-GB",
  subtitle: "Live water toxicity monitoring with living sensors: Daphnia magna on Arduino UNO Q",
  live: "● live",
  connecting: "○ connecting",
  demoBanner: "Demo mode: simulated data.",
  demoHint: "Set NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_KEY to show the real device.",
  loadError: "Could not load data:",
  noDevices: "No devices registered yet. See dashboard/README.md.",
  behaviour: "Behaviour",
  events: "Events",
  loading: "Loading…",
  footer: (window: number) => `Readings every ${window} s · Speeds are medians over all tracked animals`,
  states: {
    LEARNING: "LEARNING",
    NORMAL: "NORMAL",
    WARNING: "WARNING",
    ALARM: "ALARM",
    NO_DATA: "NO DATA",
  } as Record<DetectorState, string>,
  stateText: {
    LEARNING: "Learning the clean-water baseline",
    NORMAL: "Behaviour normal",
    WARNING: "Behaviour changing: watching closely",
    ALARM: "Toxicity alarm: valve closed",
    NO_DATA: "Too few animals measured",
  } as Record<DetectorState, string>,
  reasons: {
    "speed down": "speed down",
    "speed up": "speed up",
    "active_fraction down": "fewer animals active",
    "active_fraction up": "more animals active",
    "too few animals measured": "too few animals measured",
  } as Record<string, string>,
  // Fixed phrases the board writes into event details and device fields.
  phrases: {} as Record<string, string>,
  facts: {
    device: "Device",
    online: "online",
    offline: "offline",
    valve: "Valve controller",
    speed: "Swimming speed",
    active: "Active animals",
    tracked: "Animals tracked",
    score: "CUSUM anomaly score",
    alarmAt: (n: number) => ` / alarm at ${n}`,
    temp: "Water temperature",
    fps: "Camera rate",
  },
  mcu: { NORMAL: "NORMAL", ALARM: "ALARM", FAILSAFE: "FAIL-SAFE", UNKNOWN: "UNKNOWN" } as Record<string, string>,
  ago: { never: "never", s: (n: number) => `${n} s ago`, min: (n: number) => `${n} min ago`,
    h: (n: number) => `${n} h ago`, d: (n: number) => `${n} d ago` },
  charts: {
    speed: (unit: string) => `Swimming speed (${unit}/s)`,
    active: "Active animals (%)",
    score: "CUSUM anomaly score",
    warning: "warning",
    alarm: "alarm",
    empty: "No readings in this time range yet.",
    normalRange: "normal range",
    observedMedian: "Observed median",
    cleanWaterReference: "Clean-water reference",
    referenceRange: "Reference range (±2 robust σ)",
    warningInterval: "Warning interval",
    alarmInterval: "Alarm interval",
    stateTransitions: "State transitions",
    missingDataGap: "Missing-data gap",
    baseline: "baseline",
    temp: "Water temperature (°C)",
    animals: "Organism count",
    tracked: "tracked",
    visible: "detected",
    metricTabs: { cusum: "CUSUM", speed: "Swimming Velocity", active: "Active Ratio", organisms: "Organism Count" },
    metricSelect: "Select an analytics metric",
    summary: "Selected metric summary",
    current: "Current",
    minimum: "Minimum",
    maximum: "Maximum",
    minimumTracked: "Minimum tracked",
    maximumTracked: "Maximum tracked",
    warningThreshold: "Warning threshold",
    alarmThreshold: "Alarm threshold",
    samples: "Readings",
    legend: "Chart legend",
    scaleSelect: "CUSUM scale",
    thresholdView: "Threshold View",
    fullRange: "Full Range",
    valuesAboveRange: (count: number, maximum: string) => `${count} readings above 15 · peak ${maximum}`,
    download: "Download CSV",
  },
  comparison: {
    eyebrow: "BIOLOGICAL RESPONSE",
    title: "Baseline vs. live behavior",
    description: "Compare current Daphnia behavior with the reference reported by the monitoring device.",
    reference: "Clean-water reference",
    current: "Current response",
    currentMedian: "Current median swimming velocity",
    absoluteDeviation: "Absolute deviation",
    percentDeviation: "Deviation from baseline",
    baselineValidity: "Baseline validity",
    baselinePresent: "Present in telemetry",
    baselineUnavailable: "Not established",
    measurementTimestamp: "Measurement timestamp",
    dataFreshness: "Data freshness",
    fresh: "Fresh",
    stale: "Stale",
    noMeasurement: "No current measurement",
    monitoringState: "Monitoring state",
    sharedScale: "Shared velocity scale",
    directionBelow: "below reference",
    directionAbove: "above reference",
    atReference: "at reference",
  },
  eventsEmpty: "No events yet.",
  alerts: {
    off: "Alerts",
    on: "Alerts on",
    blocked: "Alerts blocked in this browser",
    unsupported: "This browser can't show notifications",
    hint: "Desktop notifications for warnings and alarms while this page is open",
    testTitle: "AquaSentinel alerts are on",
    testBody: "You'll be notified about warnings and alarms while this page is open.",
    titles: {
      ALARM: "🚨 Toxicity alarm",
      WARNING: "⚠️ Warning",
      MCU_FAILSAFE: "⛔ Fail-safe: valve closed",
      MONITOR_LOST: "👁️ Monitoring lost: valve closing",
    } as Record<string, string>,
  },
  camera: {
    title: "Camera snapshot",
    updated: "updated",
    empty: "No camera image has been received yet.",
    demo: "Simulated image (demo mode)",
    recent: "Recent snapshot",
    stale: "Stale snapshot",
    lastCaptured: "Last captured image",
    capturedAt: "Captured",
    unavailable: "Feed unavailable",
    fullscreen: "View image fullscreen",
    alt: "Latest annotated camera image of the flow cell",
  },
  liveCam: {
    title: "Live camera",
    statusLive: "Live video",
    statusConnecting: "Connecting to video",
    statusUnavailable: "Video unavailable",
    url: "Stream address (http://…/video)",
    show: "Show",
    hint: "A phone or tablet camera app on the same network (DroidCam: http://IP:4747/video). Only one viewer at a time.",
    blocked: "This page is served over https, so the browser blocks an http stream. Open the dashboard at http://localhost:3000 on the same network, or use an https stream address.",
    failed: "No picture. Check the address, and that no other viewer (or the board) is using the stream.",
  },
  eventCategories: {
    biological: "Biological",
    safety: "Safety",
    connection: "Connection",
    info: "Information",
  },
  eventLabels: {
    START: "App started",
    LEARNING: "Learning baseline",
    NORMAL: "Behaviour normal",
    WARNING: "Warning",
    ALARM: "Toxicity alarm",
    NO_DATA: "Too few animals",
    ALARM_SENT: "Valve close command sent",
    RESET: "Detector reset",
    MCU_NORMAL: "Valve controller: normal (valve open)",
    MCU_ALARM: "Valve controller: alarm (valve closed)",
    MCU_FAILSAFE: "Valve controller: fail-safe (valve closed)",
    TEMP_SENSOR_OK: "Temperature sensor reading",
    TEMP_SENSOR_LOST: "Temperature sensor lost",
    REMOTE_RESET: "Reset requested from the dashboard",
    REMOTE_RESET_ACK: "Request noted, reset button on the device needed",
    REMOTE_RESET_REFUSED: "Dashboard reset refused",
    MONITOR_LOST: "Monitoring lost: valve closing",
    MONITOR_OK: "Monitoring back (valve closed until reset)",
    STREAM_UNUSABLE: "Camera stream too sparse: window not judged",
    STREAM_OK: "Camera stream usable again",
  } as Record<string, string>,
  team: {
    login: "Team login",
    logout: "Sign out",
    title: "Team login",
    intro: "For team members: lets you record an alarm reset request from this page (the valve opens only with the reset button on the device). Everyone else can watch without signing in.",
    email: "E-mail",
    password: "Password",
    submit: "Sign in",
    cancel: "Cancel",
    signingIn: "Signing in…",
    failed: "Sign-in failed:",
    demo: "Team login only works with the real device (Supabase), not in demo mode.",
    notMember: "Signed in, but this account isn't on the team list, so it can't reset alarms.",
    signedInAs: (email: string) => `Signed in as ${email} (team member)`,
  },
  reset: {
    title: "Alarm reset",
    hint: "Records your request. The valve opens again only when someone presses the reset button on the device.",
    button: "Request reset",
    confirmTitle: "Request an alarm reset?",
    confirmBody:
      "This does not open the valve. It tells the team you checked the water; the valve opens only when " +
      "someone presses the reset button on the device. Only do this if you know the water is safe, for example " +
      "after changing the sample or checking the Daphnia.",
    confirm: "Yes, send the request",
    cancel: "Cancel",
    sending: "Sending…",
    waiting: "Reset requested · waiting for the device (it checks every 5 s).",
    offline: "Reset requested, but the device is offline. It waits up to 10 minutes for the device to come back.",
    received: "The device noted the request. The valve stays closed until someone presses the reset button on the device.",
    done: "Done: the reset button was pressed and the valve is open again.",
    refused:
      "The valve controller didn't accept the reset. Check the device: a fail-safe stays on while the Linux side isn't running.",
    expired: "The device didn't pick up the reset within 10 minutes. Try again, or use the button on the device.",
    failed: "Could not request the reset:",
  },
  how: {
    title: "How it works",
    intro:
      "Water fleas (Daphnia magna) react within minutes to many pollutants by changing how they swim. " +
      "AquaSentinel watches them continuously and shuts off the water when their behaviour changes.",
    steps: [
      ["Sense", "A pump moves sample water slowly through a thin glass flow cell where the Daphnia live."],
      ["Measure", "A camera and computer vision on the UNO Q's Linux processor track every animal and measure swimming speed and activity every 10 seconds."],
      ["Decide", "The behaviour is compared with a baseline learned in clean water. Persistent changes build up an evidence score; one odd moment does nothing."],
      ["Act", "On an alarm, the UNO Q's microcontroller closes the water valve by itself and shows it on the board. If the Linux side ever stops, it closes the valve too."],
    ] as [string, string][],
    note: "Readings on this page arrive live from the device.",
  },
};

export type Dict = typeof en;

const tr: Dict = {
  locale: "tr-TR",
  subtitle: "Canlı sensörlerle anlık su toksisitesi izleme: Arduino UNO Q üzerinde Daphnia magna",
  live: "● canlı",
  connecting: "○ bağlanıyor",
  demoBanner: "Demo modu: simüle edilmiş veri.",
  demoHint: "Gerçek cihazı göstermek için NEXT_PUBLIC_SUPABASE_URL ve NEXT_PUBLIC_SUPABASE_KEY ayarlayın.",
  loadError: "Veri yüklenemedi:",
  noDevices: "Henüz kayıtlı cihaz yok. dashboard/README.md dosyasına bakın.",
  behaviour: "Davranış",
  events: "Olaylar",
  loading: "Yükleniyor…",
  footer: (window: number) => `Her ${window} saniyede bir ölçüm · Hızlar, izlenen tüm hayvanların medyanıdır`,
  states: {
    LEARNING: "ÖĞRENİYOR",
    NORMAL: "NORMAL",
    WARNING: "UYARI",
    ALARM: "ALARM",
    NO_DATA: "VERİ YOK",
  },
  stateText: {
    LEARNING: "Temiz su referansı öğreniliyor",
    NORMAL: "Davranış normal",
    WARNING: "Davranış değişiyor: yakından izleniyor",
    ALARM: "Toksisite alarmı: vana kapalı",
    NO_DATA: "Ölçülen hayvan sayısı yetersiz",
  },
  reasons: {
    "speed down": "hız düştü",
    "speed up": "hız arttı",
    "active_fraction down": "aktif hayvan azaldı",
    "active_fraction up": "aktif hayvan arttı",
    "too few animals measured": "ölçülen hayvan sayısı yetersiz",
  },
  phrases: {
    "valve closing": "vana kapanıyor",
    "detector evidence cleared after MCU reset": "MCU sıfırlandı, kanıt temizlendi",
    "valve controller did not accept the reset": "vana kontrolcüsü sıfırlamayı kabul etmedi",
    "requested by ": "isteyen: ",
    "no camera image": "kamera görüntüsü yok",
    "too few animals visible": "görünen hayvan sayısı yetersiz",
    "valve stays closed until reset": "vana sıfırlanana kadar kapalı kalır",
    ", window ": ", pencere ",
    "Simulated data": "Simüle veri",
  },
  facts: {
    device: "Cihaz",
    online: "çevrimiçi",
    offline: "çevrimdışı",
    valve: "Vana kontrolcüsü",
    speed: "Yüzme hızı",
    active: "Aktif hayvanlar",
    tracked: "İzlenen hayvan",
    score: "CUSUM anomali skoru",
    alarmAt: (n: number) => ` / alarm: ${n}`,
    temp: "Su sıcaklığı",
    fps: "Kamera hızı",
  },
  mcu: { NORMAL: "NORMAL", ALARM: "ALARM", FAILSAFE: "GÜVENLİ MOD", UNKNOWN: "BİLİNMİYOR" },
  ago: { never: "hiç", s: (n: number) => `${n} sn önce`, min: (n: number) => `${n} dk önce`,
    h: (n: number) => `${n} sa önce`, d: (n: number) => `${n} gün önce` },
  charts: {
    speed: (unit: string) => `Yüzme hızı (${unit}/sn)`,
    active: "Aktif hayvanlar (%)",
    score: "CUSUM anomali skoru",
    warning: "uyarı",
    alarm: "alarm",
    empty: "Bu zaman aralığında henüz ölçüm yok.",
    normalRange: "normal aralık",
    observedMedian: "Gözlenen medyan",
    cleanWaterReference: "Temiz su referansı",
    referenceRange: "Referans aralığı (±2 dayanıklı σ)",
    warningInterval: "Uyarı aralığı",
    alarmInterval: "Alarm aralığı",
    stateTransitions: "Durum geçişleri",
    missingDataGap: "Eksik veri aralığı",
    baseline: "referans",
    temp: "Su sıcaklığı (°C)",
    animals: "Organizma sayısı",
    tracked: "izlenen",
    visible: "algılanan",
    metricTabs: { cusum: "CUSUM", speed: "Yüzme Hızı", active: "Aktiflik Oranı", organisms: "Organizma Sayısı" },
    metricSelect: "Analiz metriği seçin",
    summary: "Seçili metrik özeti",
    current: "Güncel",
    minimum: "En düşük",
    maximum: "En yüksek",
    minimumTracked: "En az izlenen",
    maximumTracked: "En çok izlenen",
    warningThreshold: "Uyarı eşiği",
    alarmThreshold: "Alarm eşiği",
    samples: "Ölçüm",
    legend: "Grafik göstergesi",
    scaleSelect: "CUSUM ölçeği",
    thresholdView: "Eşik Görünümü",
    fullRange: "Tam Aralık",
    valuesAboveRange: (count: number, maximum: string) => `15 üzeri ${count} ölçüm · en yüksek ${maximum}`,
    download: "CSV indir",
  },
  comparison: {
    eyebrow: "BİYOLOJİK YANIT",
    title: "Referans ve canlı davranış",
    description: "Güncel Daphnia davranışını izleme cihazının bildirdiği referansla karşılaştırın.",
    reference: "Temiz su referansı",
    current: "Güncel yanıt",
    currentMedian: "Güncel medyan yüzme hızı",
    absoluteDeviation: "Mutlak sapma",
    percentDeviation: "Referansa göre sapma",
    baselineValidity: "Referans geçerliliği",
    baselinePresent: "Telemetride mevcut",
    baselineUnavailable: "Oluşturulmadı",
    measurementTimestamp: "Ölçüm zamanı",
    dataFreshness: "Veri güncelliği",
    fresh: "Güncel",
    stale: "Eski",
    noMeasurement: "Güncel ölçüm yok",
    monitoringState: "İzleme durumu",
    sharedScale: "Ortak hız ölçeği",
    directionBelow: "referansın altında",
    directionAbove: "referansın üstünde",
    atReference: "referans düzeyinde",
  },
  eventsEmpty: "Henüz olay yok.",
  alerts: {
    off: "Uyarılar",
    on: "Uyarılar açık",
    blocked: "Bu tarayıcıda bildirimler engelli",
    unsupported: "Bu tarayıcı bildirim gösteremiyor",
    hint: "Bu sayfa açıkken uyarı ve alarmlar için masaüstü bildirimi",
    testTitle: "AquaSentinel uyarıları açık",
    testBody: "Bu sayfa açıkken uyarı ve alarmlardan haberdar olacaksınız.",
    titles: {
      ALARM: "🚨 Toksisite alarmı",
      WARNING: "⚠️ Uyarı",
      MCU_FAILSAFE: "⛔ Güvenli mod: vana kapalı",
      MONITOR_LOST: "👁️ İzleme kesildi: vana kapanıyor",
    },
  },
  camera: {
    title: "Kamera görüntüsü",
    updated: "güncellendi",
    empty: "Henüz kameradan görüntü alınmadı.",
    demo: "Simüle görüntü (demo modu)",
    recent: "Güncel görüntü",
    stale: "Eski görüntü",
    lastCaptured: "Son yakalanan görüntü",
    capturedAt: "Yakalanma zamanı",
    unavailable: "Görüntü akışı kullanılamıyor",
    fullscreen: "Görüntüyü tam ekranda aç",
    alt: "Akış hücresinin işaretlenmiş son kamera görüntüsü",
  },
  liveCam: {
    title: "Canlı kamera",
    statusLive: "Canlı video",
    statusConnecting: "Videoya bağlanılıyor",
    statusUnavailable: "Video kullanılamıyor",
    url: "Akış adresi (http://…/video)",
    show: "Göster",
    hint: "Aynı ağdaki bir telefon ya da tablet kamera uygulaması (DroidCam: http://IP:4747/video). Aynı anda tek izleyici.",
    blocked: "Bu sayfa https ile sunuluyor, tarayıcı http akışını engeller. Panoyu aynı ağda http://localhost:3000 adresinde aç ya da https bir akış adresi kullan.",
    failed: "Görüntü yok. Adresi ve akışı başka bir izleyicinin (ya da kartın) kullanmadığını kontrol et.",
  },
  eventCategories: {
    biological: "Biyolojik",
    safety: "Güvenlik",
    connection: "Bağlantı",
    info: "Bilgi",
  },
  eventLabels: {
    START: "Uygulama başladı",
    LEARNING: "Referans öğreniliyor",
    NORMAL: "Davranış normal",
    WARNING: "Uyarı",
    ALARM: "Toksisite alarmı",
    NO_DATA: "Hayvan sayısı yetersiz",
    ALARM_SENT: "Vana kapatma komutu gönderildi",
    RESET: "Dedektör sıfırlandı",
    MCU_NORMAL: "Vana kontrolcüsü: normal (vana açık)",
    MCU_ALARM: "Vana kontrolcüsü: alarm (vana kapalı)",
    MCU_FAILSAFE: "Vana kontrolcüsü: güvenli mod (vana kapalı)",
    TEMP_SENSOR_OK: "Sıcaklık sensörü okuyor",
    TEMP_SENSOR_LOST: "Sıcaklık sensörü kayıp",
    REMOTE_RESET: "Panelden sıfırlama istendi",
    REMOTE_RESET_ACK: "İstek kaydedildi, cihazdaki düğme gerekli",
    REMOTE_RESET_REFUSED: "Panelden sıfırlama reddedildi",
    MONITOR_LOST: "İzleme kesildi: vana kapanıyor",
    MONITOR_OK: "İzleme geri geldi (vana sıfırlanana kadar kapalı)",
    STREAM_UNUSABLE: "Kamera akışı yetersiz: pencere değerlendirilmedi",
    STREAM_OK: "Kamera akışı yeniden kullanılabilir",
  },
  team: {
    login: "Ekip girişi",
    logout: "Çıkış",
    title: "Ekip girişi",
    intro: "Ekip üyeleri için: bu sayfadan alarm sıfırlama isteği bırakabilirsiniz (vana yalnızca cihazdaki sıfırlama düğmesiyle açılır). Diğer herkes giriş yapmadan izleyebilir.",
    email: "E-posta",
    password: "Şifre",
    submit: "Giriş yap",
    cancel: "Vazgeç",
    signingIn: "Giriş yapılıyor…",
    failed: "Giriş başarısız:",
    demo: "Ekip girişi yalnızca gerçek cihazla (Supabase) çalışır, demo modunda çalışmaz.",
    notMember: "Giriş yapıldı, ancak bu hesap ekip listesinde değil; alarm sıfırlayamaz.",
    signedInAs: (email: string) => `${email} olarak giriş yapıldı (ekip üyesi)`,
  },
  reset: {
    title: "Alarm sıfırlama",
    hint: "İsteğinizi kaydeder. Vana yalnızca cihazdaki sıfırlama düğmesine biri bastığında yeniden açılır.",
    button: "Sıfırlama iste",
    confirmTitle: "Alarm sıfırlama istensin mi?",
    confirmBody:
      "Bu işlem vanayı açmaz. Ekibe suyu kontrol ettiğinizi bildirir; vana yalnızca cihazdaki sıfırlama " +
      "düğmesine biri bastığında açılır. Yalnızca suyun güvenli olduğunu biliyorsanız yapın; örneğin " +
      "numuneyi değiştirdikten veya Daphnia'ları kontrol ettikten sonra.",
    confirm: "Evet, isteği gönder",
    cancel: "Vazgeç",
    sending: "Gönderiliyor…",
    waiting: "Sıfırlama istendi · cihaz bekleniyor (5 saniyede bir kontrol eder).",
    offline: "Sıfırlama istendi, ancak cihaz çevrimdışı. Cihazın geri gelmesi 10 dakikaya kadar beklenir.",
    received: "Cihaz isteği kaydetti. Vana, cihazdaki sıfırlama düğmesine biri basana kadar kapalı kalır.",
    done: "Tamam: sıfırlama düğmesine basıldı, vana yeniden açık.",
    refused:
      "Vana kontrolcüsü sıfırlamayı kabul etmedi. Cihazı kontrol edin: Linux tarafı çalışmıyorken güvenli mod açık kalır.",
    expired: "Cihaz sıfırlama isteğini 10 dakika içinde almadı. Tekrar deneyin veya cihazdaki düğmeyi kullanın.",
    failed: "Sıfırlama istenemedi:",
  },
  how: {
    title: "Nasıl çalışır?",
    intro:
      "Su pireleri (Daphnia magna) birçok kirleticiye dakikalar içinde yüzme davranışlarını değiştirerek tepki verir. " +
      "AquaSentinel onları sürekli izler ve davranışları değiştiğinde suyu keser.",
    steps: [
      ["Algıla", "Bir pompa, numune suyunu Daphnia'ların yaşadığı ince cam akış hücresinden yavaşça geçirir."],
      ["Ölç", "UNO Q'nun Linux işlemcisindeki kamera ve görüntü işleme her hayvanı izler; yüzme hızını ve aktiviteyi 10 saniyede bir ölçer."],
      ["Karar ver", "Davranış, temiz suda öğrenilen referansla karşılaştırılır. Kalıcı değişimler bir kanıt skoru biriktirir; tek bir tuhaf an hiçbir şey yapmaz."],
      ["Harekete geç", "Alarmda UNO Q'nun mikrodenetleyicisi vanayı kendi başına kapatır ve durumu kart üzerinde gösterir. Linux tarafı durursa da vanayı kapatır."],
    ],
    note: "Bu sayfadaki ölçümler cihazdan canlı olarak gelir.",
  },
};

const DICTS: Record<Lang, Dict> = { en, tr };
const STORAGE_KEY = "aquasentinel-lang";

interface LangState {
  lang: Lang;
  t: Dict;
  setLang: (lang: Lang) => void;
}

const LangContext = createContext<LangState>({ lang: "en", t: en, setLang: () => {} });

function initialLang(): Lang {
  try {
    const param = new URLSearchParams(window.location.search).get("lang");
    if (param === "tr" || param === "en") return param;
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "tr" || saved === "en") return saved;
  } catch {
    // storage blocked: fall through to the browser language
  }
  return navigator.language?.toLowerCase().startsWith("tr") ? "tr" : "en";
}

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>("en");
  useEffect(() => setLangState(initialLang()), []);
  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);
  const setLang = (next: Lang) => {
    setLangState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // not remembered, but the switch still works
    }
  };
  return <LangContext.Provider value={{ lang, t: DICTS[lang], setLang }}>{children}</LangContext.Provider>;
}

export function useLang(): LangState {
  return useContext(LangContext);
}

/** Translate detector reasons and the board's fixed phrases inside free text,
 * e.g. "valve closing (speed down)" -> "vana kapanıyor (hız düştü)". */
export function translateReason(text: string, t: Dict): string {
  const pairs = [...Object.entries(t.phrases), ...Object.entries(t.reasons)];
  return pairs.reduce((acc, [key, value]) => acc.split(key).join(value), text);
}
