"""Telegram messages to the team when something needs attention.

Runs in its own thread so the camera loop never waits on the network. A
message that can't be sent is retried a few times, then dropped: an alarm
from an hour ago is no longer news, and the dashboard keeps the full log.
Repeated warnings are throttled so a detector hovering around the warning
threshold can't flood the chat.

Standard library only.
"""

import json
import queue
import threading
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime

RETRY_DELAYS_S = (5, 15, 45)

MESSAGES = {
    "tr": {
        "START": "AquaSentinel başladı: {detail}",
        "WARNING": "⚠️ Uyarı: Daphnia davranışı değişiyor ({detail}). Yakından izleniyor.",
        "ALARM": "🚨 TOKSİSİTE ALARMI: {detail}. Vana kapatıldı.",
        "NORMAL": "✅ Normale döndü: vana tekrar açık.",
        "FAILSAFE": "⛔ Güvenli mod: vana kapalı. Linux tarafından sinyal gelmiyor ya da kart yeniden başladı.",
        "TEMP_SENSOR_LOST": "🌡️ Sıcaklık sensörü okunamıyor.",
        "MONITOR_LOST": "👁️ İzleme kesildi: {detail}. Daphnia'lar izlenemediği için vana kapatılıyor. "
                        "Kamerayı, ışığı ve akış hücresini kontrol edin.",
        "MONITOR_OK": "✅ İzleme geri geldi. Vana, biri sıfırlayana kadar kapalı kalır.",
    },
    "en": {
        "START": "AquaSentinel started: {detail}",
        "WARNING": "⚠️ Warning: Daphnia behaviour is changing ({detail}). Watching closely.",
        "ALARM": "🚨 TOXICITY ALARM: {detail}. Valve closed.",
        "NORMAL": "✅ Back to normal: valve open again.",
        "FAILSAFE": "⛔ Fail-safe: valve closed. No signal from the Linux side, or the board restarted.",
        "TEMP_SENSOR_LOST": "🌡️ Temperature sensor not reading.",
        "MONITOR_LOST": "👁️ Monitoring lost: {detail}. The valve is closing because the Daphnia can't be "
                        "watched. Check the camera, the light and the flow cell.",
        "MONITOR_OK": "✅ Monitoring is back. The valve stays closed until someone resets it.",
    },
}
REASONS_TR = {
    "speed down": "yüzme hızı düştü",
    "speed up": "yüzme hızı arttı",
    "active_fraction down": "aktif hayvan azaldı",
    "active_fraction up": "aktif hayvan arttı",
    "no camera image": "kamera görüntüsü yok",
    "too few animals visible": "görünen hayvan sayısı yetersiz",
}


class TelegramNotifier:
    def __init__(
        self,
        token: str,
        chat_id: str,
        lang: str = "tr",
        device: str = "",
        api: str = "https://api.telegram.org",
        warning_gap_s: float = 600.0,
        log=print,
    ):
        self.base = f"{api.rstrip('/')}/bot{token}"
        self.chat_id = str(chat_id)
        self.lang = lang if lang in MESSAGES else "en"
        self.device = device
        self.warning_gap_s = warning_gap_s
        self.log = log
        self.sent = 0
        self._last_warning = -float("inf")
        self._queue: queue.Queue = queue.Queue()
        self._thread = threading.Thread(target=self._run, name="telegram", daemon=True)
        self._thread.start()

    def notify(self, kind: str, detail: str = "", photo: bytes | None = None) -> None:
        """Queue a message; never blocks."""
        self._queue.put((kind, detail, photo, time.monotonic()))

    def close(self, timeout: float = 5.0) -> None:
        self._queue.put(None)
        self._thread.join(timeout)

    def text(self, kind: str, detail: str) -> str:
        if self.lang == "tr":
            for en, tr in REASONS_TR.items():
                detail = detail.replace(en, tr)
        template = MESSAGES[self.lang].get(kind, "{detail}")
        body = template.format(detail=detail or "-")
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"{body}\n{self.device} · {stamp}" if self.device else f"{body}\n{stamp}"

    def _run(self) -> None:
        while True:
            item = self._queue.get()
            if item is None:
                return
            kind, detail, photo, queued_at = item
            if kind == "WARNING":
                if queued_at - self._last_warning < self.warning_gap_s:
                    continue
                self._last_warning = queued_at
            message = self.text(kind, detail)
            for attempt, delay in enumerate((0, *RETRY_DELAYS_S)):
                if delay and self._wait(delay):
                    return
                try:
                    if photo:
                        self._send_photo(message, photo)
                    else:
                        self._post_json("sendMessage", {"chat_id": self.chat_id, "text": message})
                    self.sent += 1
                    break
                except Exception as err:
                    if attempt == len(RETRY_DELAYS_S):
                        self.log(f"telegram: gave up on {kind} message: {self._describe(err)}")

    def _wait(self, seconds: float) -> bool:
        """Sleep, but stop early if close() was called. Returns True when closing."""
        try:
            item = self._queue.get(timeout=seconds)
        except queue.Empty:
            return False
        if item is None:
            return True
        self._queue.put(item)  # keep it for later
        return False

    def _post_json(self, method: str, payload: dict) -> None:
        request = urllib.request.Request(
            f"{self.base}/{method}", data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=15) as response:
            response.read()

    def _send_photo(self, caption: str, jpeg: bytes) -> None:
        boundary = uuid.uuid4().hex
        parts = [
            f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{self.chat_id}\r\n'.encode(),
            f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode(),
            (f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="snapshot.jpg"\r\n'
             "Content-Type: image/jpeg\r\n\r\n").encode() + jpeg + b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
        request = urllib.request.Request(
            f"{self.base}/sendPhoto", data=b"".join(parts),
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
        with urllib.request.urlopen(request, timeout=30) as response:
            response.read()

    @staticmethod
    def _describe(err: Exception) -> str:
        if isinstance(err, urllib.error.HTTPError):
            try:
                return f"HTTP {err.code} {json.loads(err.read().decode()).get('description', '')}".strip()
            except Exception:
                return f"HTTP {err.code}"
        return str(getattr(err, "reason", err))
