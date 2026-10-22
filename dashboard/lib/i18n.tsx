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
    score: "Evidence score",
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
    score: (max: number) => `Evidence score (CUSUM, shown up to ${max})`,
    warning: "warning",
    alarm: "alarm",
    empty: "No readings in this time range yet.",
    normalRange: "normal range",
    baseline: "baseline",
    temp: "Water temperature (°C)",
    animals: "Animals",
    tracked: "tracked",
    visible: "visible",
    download: "Download CSV",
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
    } as Record<string, string>,
  },
  camera: {
    title: "Camera",
    updated: "updated",
    empty: "No camera image yet.",
    demo: "Simulated image (demo mode)",
    alt: "Latest annotated camera image of the flow cell",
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
  } as Record<string, string>,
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
    score: "Kanıt skoru",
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
    score: (max: number) => `Kanıt skoru (CUSUM, en fazla ${max} gösterilir)`,
    warning: "uyarı",
    alarm: "alarm",
    empty: "Bu zaman aralığında henüz ölçüm yok.",
    normalRange: "normal aralık",
    baseline: "referans",
    temp: "Su sıcaklığı (°C)",
    animals: "Hayvanlar",
    tracked: "izlenen",
    visible: "görünen",
    download: "CSV indir",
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
    },
  },
  camera: {
    title: "Kamera",
    updated: "güncellendi",
    empty: "Henüz kamera görüntüsü yok.",
    demo: "Simüle görüntü (demo modu)",
    alt: "Akış hücresinin işaretlenmiş son kamera görüntüsü",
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
