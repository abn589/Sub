from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import requests
from bs4 import BeautifulSoup
import webvtt
import os

# المعرف الشخصي الخاص بك
AUTHORIZED_USER_ID = 6845355015

async def get_subtitle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != AUTHORIZED_USER_ID:
        await update.message.reply_text("❌ هذا البوت خاص، لا يمكنك استخدامه.")
        return

    if not context.args:
        await update.message.reply_text("❗ أرسل رابط أو أكثر بعد الأمر /getsub")
        return

    urls = context.args

    for url in urls:
        await update.message.reply_text(f"🔍 جاري البحث عن الترجمة من الرابط:\n{url}")
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            track = soup.find("track")
            if not track or not track.get("src"):
                await update.message.reply_text("❌ لم يتم العثور على ملف الترجمة.")
                continue

            subtitle_url = track['src']
            subtitle_data = requests.get(subtitle_url)
            if subtitle_data.status_code != 200:
                await update.message.reply_text("⚠️ لم أستطع تحميل ملف الترجمة.")
                continue

            vtt_file = "subtitle.vtt"
            srt_file = "subtitle.srt"
            with open(vtt_file, "wb") as f:
                f.write(subtitle_data.content)

            # تحويل vtt إلى srt
            webvtt.read(vtt_file).save_as_srt(srt_file)

            await update.message.reply_document(document=open(srt_file, "rb"), filename="subtitle.srt")

            os.remove(vtt_file)
            os.remove(srt_file)

        except Exception as e:
            await update.message.reply_text(f"❌ خطأ: {e}")

if __name__ == "__main__":
    app = ApplicationBuilder().token("8239610345:AAHq4jst8LQ4o6Q4fQ7RIi5Bnp0Lx4BPfPM").build()
    app.add_handler(CommandHandler("getsub", get_subtitle))
    print("✅ البوت يعمل الآن...")
    app.run_polling()