# ESP32 ulanish sxemasi (matn)

```text
DS18B20 x4: DQ ───────── ESP32 GPIO4
             4.7 kΩ: GPIO4/DQ ── 3V3
             VDD ── 3V3; GND ── GND
OLED: SDA ── GPIO21, SCL ── GPIO22, VCC ── 3V3, GND ── GND
5V maket rele IN ── GPIO26, VCC ── mos 5V manba, GND ── ESP32 GND
LED: GPIO2 (board LED mavjud bo‘lsa tashqi LED talab qilinmaydi)
Ventilyator: +5V ── fan ── MOSFET drain; source ── GND;
             GPIO orqali gate rezistor; fan ustiga flyback diod.
```

DS18B20 sensorlari bitta 1-Wire liniyada umumiy ishlaydi. Har bir sensor ROM ID ni alohida o‘qib, qaysi xona ekanini yozib oling va firmware tartibiga moslang. Rele modulining mantiqiy kirish kuchlanishini tekshiring. ESP32 5V toleransli GPIO биш emas; GPIO pinlarga 5V bermang.
