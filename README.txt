MAKTAB DARSLAR JADVALI TELEGRAM BOT — STARTER

1) Python 3.10+ o'rnating.
2) Papkaga bot.py, school_schedule.json va requirements.txt fayllarini joylang.
3) Terminalda:
   pip install -r requirements.txt
4) @BotFather dan bot token oling.
5) Tokenni muhit o'zgaruvchisi sifatida belgilang:
   Windows PowerShell: $env:BOT_TOKEN="TOKEN"
   Linux/macOS: export BOT_TOKEN="TOKEN"
6) Administrator Telegram ID (ixtiyoriy, report uchun):
   Windows: $env:ADMIN_IDS="123456789"
   Linux/macOS: export ADMIN_IDS="123456789"
7) Ishga tushiring:
   python bot.py

Bot funksiyalari:
- O'qituvchi ism orqali ro'yxatdan o'tadi (qisman qidiruv ham ishlaydi).
- Bugungi jadval, haftalik kunlar bo'yicha jadval.
- Darsga kirgan/chiqqan vaqtini qayd qilish.
- /report faqat ADMIN_IDS dagi foydalanuvchilar uchun.

Eslatma: bot doimiy ishlashi uchun server/VPS yoki kompyuter bot ishlayotgan paytda yoqilgan bo'lishi kerak.

JADVAL VAQTINI TUZATISH:
1-dars 08:00–08:45
2-dars 08:50–09:35
3-dars 09:40–10:25
4-dars 10:30–11:15 (Excelda 0:30 deb yozilgan edi)
5-dars 11:20–12:05
6-dars 12:25–13:10
7-dars 13:15–13:55
8-dars 14:00–14:40
9-dars 14:45–15:25
10-dars 15:30–16:10
11-dars 16:15–16:55
12-dars 17:00–17:40

Kiritilgan vaqt tuzatishlari Excel nusxasida sariq emas, comment bilan izohlangan.
