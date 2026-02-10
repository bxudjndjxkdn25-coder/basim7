import os
import time
import telebot
from telebot import types
from playwright.sync_api import sync_playwright
from threading import Thread

# --- إعدادات البوت ---
API_TOKEN = '8414464648:AAEOPa54U1ZgZ8283KWCqFz24u1B8AE6Avw'
bot = telebot.TeleBot(API_TOKEN)

# --- لوحة التحكم (الأزرار) ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add('➕ إضافة حساب واتساب', '🚨 بدء بلاغ جماعي')
    markup.add('ℹ️ حالة السيرفر')
    return markup

@bot.message_handler(commands=['start'])
def welcome(message):
    bot.send_message(message.chat.id, "✅ نظام البلاغات السحابي جاهز للعمل على الحساب الجديد.", reply_markup=main_menu())

# --- وظيفة استخراج كود الواتساب (Playwright) ---
def get_whatsapp_code(chat_id, phone):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        page = context.new_page()
        
        try:
            bot.send_message(chat_id, f"⏳ جاري الاتصال بواتساب للرقم {phone}...")
            page.goto("https://web.whatsapp.com", timeout=60000)
            
            # الضغط على ربط برقم الهاتف
            link_selector = "text='Link with phone number'"
            page.wait_for_selector(link_selector, timeout=30000)
            page.click(link_selector)
            
            # إدخال الرقم
            page.fill("input[type='text']", phone)
            page.click("text='Next'")
            
            # استخراج الكود
            time.sleep(10)
            codes = page.query_selector_all("div[data-ref] span")
            pairing_code = "".join([c.inner_text() for c in codes])
            
            if pairing_code:
                bot.send_message(chat_id, f"✅ كود الربط الخاص بك هو:\n\n`{pairing_code}`\n\nأدخله في هاتفك الآن.", parse_mode="Markdown")
            else:
                bot.send_message(chat_id, "❌ فشل استخراج الكود تلقائياً، حاول مجدداً.")
                
        except Exception as e:
            bot.send_message(chat_id, f"⚠️ خطأ في السيرفر: {str(e)[:50]}")
        finally:
            browser.close()

# --- معالجة الأزرار ---
@bot.message_handler(func=lambda m: m.text == '➕ إضافة حساب واتساب')
def ask_for_phone(message):
    msg = bot.send_message(message.chat.id, "أرسل رقمك الآن (مثال: 967xxxxxxxx):")
    bot.register_next_step_handler(msg, lambda m: Thread(target=get_whatsapp_code, args=(m.chat.id, m.text)).start())

@bot.message_handler(func=lambda m: m.text == '🚨 بدء بلاغ جماعي')
def report_options(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("10 بلاغات (بدون حظر)", callback_data="r_10_n"),
               types.InlineKeyboardButton("10 بلاغات (مع حظر)", callback_data="r_10_y"))
    bot.send_message(message.chat.id, "اختر نوع البلاغ للرقم الهدف:", reply_markup=markup)

# تشغيل البوت
if __name__ == "__main__":
    bot.polling(none_stop=True)
