"""AquaSentinel hardware test — Linux side.

Walks through each part once, printing what should happen (in Turkish, for
the lab team), then keeps printing temperature and button state.
"""

import time

from arduino.app_utils import App, Bridge

done = False


def say(text):
    print(text, flush=True)


def all_off():
    for name in ("set_valve", "set_pump", "set_buzzer"):
        try:
            Bridge.call(name, 0, timeout=2)
        except (TimeoutError, ValueError):
            pass


def describe_temp(value):
    if value <= -127:
        return "SENSÖR BULUNAMADI (kablolama veya D2/4,7 kΩ kontrol edin)"
    if value <= -126:
        return "BOZUK OKUMA (CRC hatası; kabloları ve direnci kontrol edin)"
    return f"{value:.2f} °C"


def run_sequence():
    say("=== AquaSentinel donanım testi ===")

    say("[1/5] Sıcaklık sensörü okunuyor...")
    say("      Sonuç: " + describe_temp(Bridge.call("read_temp", timeout=5)))

    say("[2/5] Butona 10 saniye içinde basın...")
    deadline = time.monotonic() + 10
    pressed = False
    while time.monotonic() < deadline:
        if Bridge.call("read_button", timeout=2):
            pressed = True
            break
        time.sleep(0.1)
    say("      Sonuç: " + ("BASILDI ✓" if pressed else "basılmadı ✗ (D4 ve GND bağlantısını kontrol edin)"))

    say("[3/5] Buzzer 1 saniye ötmeli...")
    Bridge.call("set_buzzer", 1, timeout=2)
    time.sleep(1)
    Bridge.call("set_buzzer", 0, timeout=2)

    say("[4/5] Vana 3 saniye açılacak: açılırken ve kapanırken 'tık' sesi duymalısınız...")
    Bridge.call("set_valve", 1, timeout=2)
    time.sleep(3)
    Bridge.call("set_valve", 0, timeout=2)

    say("[5/5] Pompa 5 saniye çalışacak...")
    Bridge.call("set_pump", 1, timeout=2)
    time.sleep(5)
    Bridge.call("set_pump", 0, timeout=2)

    say("=== Test bitti. Tüm çıkışlar kapalı. Sıcaklık ve buton her 2 saniyede yazdırılıyor. ===")


def loop():
    global done
    try:
        if not done:
            all_off()
            run_sequence()
            done = True
        temp = Bridge.call("read_temp", timeout=5)
        button = Bridge.call("read_button", timeout=2)
        say(f"sıcaklık: {describe_temp(temp)}   buton: {'basılı' if button else '-'}")
    except (TimeoutError, ValueError) as err:
        say(f"MCU bağlantı hatası: {err}")
        all_off()
    time.sleep(2)


App.run(user_loop=loop)
