# HotelFlow — Mehmonxona boshqaruv axborot tizimi

## Imkoniyatlar
- Xonalar ro'yxati va bandlik holati
- Mehmon tomonidan bron so'rovi yuborish
- Admin panel: xonalar, mehmonlar, bronlar
- Bronni tasdiqlash/bekor qilish
- To'lov holatini belgilash
- PostgreSQL (serverda) yoki SQLite (lokalda)

## Lokal ishga tushirish
1. Python 3.11 yoki undan yangi versiyani o'rnating.
2. Terminalda loyiha papkasiga kiring.
3. Buyruqlar:
   ```bash
   python -m venv venv
   ```
   Windows:
   ```bat
   venv\\Scripts\\activate
   ```
   Keyin:
   ```bash
   pip install -r requirements.txt
   flask --app app init-db
   python app.py
   ```
4. Brauzerda `http://127.0.0.1:5000` ni oching.

## Demo administrator
- Login: `admin`
- Parol: `Hotel2026!`

Birinchi kirgandan keyin demo parolini almashtirish va SECRET_KEY ni maxfiy saqlash tavsiya etiladi.

## Internetga joylash
Render platformasida yangi Web Service yarating va shu loyiha papkasini GitHub orqali ulang. `render.yaml` konfiguratsiyasi web xizmat va PostgreSQL bazasini yaratish uchun tayyorlangan. Deploy tugagach Render bergan `https://...onrender.com` manzilida sayt ochiladi.

## Loyiha metodologiyasi
Ish Agile yondashuvi asosida kichik iteratsiyalarga ajratiladi:
1. Talablarni yig'ish va rejalashtirish.
2. Xonalar hamda bron moduli.
3. Mehmonlar va admin paneli.
4. To'lov holati va sinov.
5. Fikr-mulohaza asosida takomillashtirish.

## Eslatma
Bu o'quv loyihasi prototipi. Haqiqiy tijoriy foydalanishdan oldin parolni o'zgartirish, xavfsizlik tekshiruvi, bron sanalari to'qnashuvini tekshirish, audit jurnali va zaxira nusxalashni kuchaytirish kerak.
