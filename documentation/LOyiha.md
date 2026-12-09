# Loyihaning fizik modeli va himoya uchun izoh

## Arxitektura
ESP32 DS18B20 sensorlarini o‘qiydi, OLEDda ko‘rsatadi va har 5 soniyada FastAPI ga JSON yuboradi. API validatsiyadan o‘tkazib, SQLite ga qayd qiladi, statsionar tenglamani yechadi va xavfsiz boshqaruv holatini qaytaradi. React paneli statusni 2 soniyada yangilaydi. Sensor bo‘lmaganda backend demo qiymatlar yaratadi; `source` maydoni demo va real qurilmani ajratadi.

## Issiqlik balansi
Xonalararo oqim `Kij(Tj−Ti)`, tashqi muhitga oqim `Kie(Te−Ti)` deb olinadi. Statsionar holatda yig‘indi nol:

- `(K12+K1e)T1 − K12T2 = Q1 + K1eTe`
- `−K12T1 +(K12+K23+K2e)T2 −K23T3 = Q2 + K2eTe`
- `−K23T2 +(K23+K3e)T3 = Q3 + K3eTe`

Shu koeffitsiyentlarda A diagonal ustun bo‘lib, musbat issiqlik o'tkazuvchanliklar yechimni barqaror qiladi. `Q` — ichki issiqlik quvvati (W), `T` — harorat (°C); ular alohida fizik o‘lchamlardir. Boshlang‘ich quvvatlar va K lar sun’iy namunalar. Bino uchun ularni tajribada identifikatsiya qilish zarur.

Dinamik tenglama: `Ci dTi/dt = Qi + ΣKij(Tj−Ti)+Kie(Te−Ti)`, bunda `Ci` J/K. MATLAB misolida Te sutkalik sinus sifatida o‘zgaradi. Modelning statsionar yechimi Te doimiy bo‘lgandagina dinamik yechimning muvozanat nuqtasiga mos keladi.

Balans tekshiruvi API tajribasida har xona uchun RHS issiqlik oqimlari ko‘rinishida chiqariladi. MATLAB statsionar qoldiq normasi `norm(A*Tss-B,2)` hisoblanadi. Sensor bilan taqqoslash vaqti bir xil, o‘lчash nuqtasi ko‘rsatilgan namunalardan amalga oshirilishi lozim.

## Kalibrlash va tajribalar
Tajriba API si `outside`, `q`, `k12`, `k23`, `kie` ni qabul qiladi. K ni kalibrlash uchun turli tashqi harorat va issiqlik quvvati bosqichlarida sensor o‘lchovlarini to‘plang, keyin parametrlarni model-sensor xatolar kvadratlari yig‘indisini minimallashtirib moslang. Hozirgi API faqat parametr bilan hisoblaydi; avtomatik optimallashtirish va tajriba tarixini o‘qish endpointi keyingi kengaytma sifatida qolgan.

## Himoya uchun loyiha tavsifi
Loyiha uch xonali uyda haroratni o‘lchash, issiqlik almashinuvini matematik model bilan baholash va past kuchlanishli isitish maketini boshqarishni birlashtiradi. ESP32 datchiklar shlyuzi, FastAPI hisoblash va saqlash qatlami, React esa ko‘rinadigan monitoring qatlami vazifasini bajaradi. Asosiy natijalar: jonli harorat kartalari, interaktiv SVG plan, vaqt grafigi, statsionar hisob, tajriba hisoblagichi, SQLite tarix va xavfsizlik shartlari. Sinov stendida sensorlar bilan solishtirish orqali fizik parametrlarni moslash ko‘zda tutiladi.

## Cheklovlar
- Maketdagi `Q` boshlang‘ich fizik model parametri; realisitik uydagi elektr isitkichning boshqaruv quvvati deb qabul qilinmasin.
- Isitish chiqishlari API holatidan ESP32 ga olinadi va bitta rele chiqishiga jamlanadi. Alohida rele kanallari bo‘lmasa uch xona isitkichini mustaqil boshqarish mumkin emas; xavfsiz demo uchun bitta past kuchlanishli maket yukidan foydalaning.
- ESP32 da ROM ID tartibi aniqlangach, firmware indekslarini sensor joyiga moslab qat’iy belgilang.
- Haqiqiy isitkichda mustaqil termik himoya, sug‘urta va elektr mutaxassisi talab etiladi; ushbu loyiha faqat past kuchlanishli o‘quv maketi.
