import asyncio
import os
import sys
import random
from io import BytesIO
from PIL import Image, ImageEnhance, ImageFilter

# ضبط حلقة الأحداث (Event Loop) بالطريقة الحديثة المتوافقة كلياً لمنع الأخطاء البرمجية
try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

from telethon import TelegramClient, events, errors
from telethon.tl.functions.photos import UploadProfilePhotoRequest

# 📌 توكن البوت الخاص بك (شغال وجاهز)
BOT_TOKEN = '8516188972:AAFFuddwPAxsftHUHbE_nZnAYaAmT2zWuno'

# التأكد من إنشاء المجلد الخاص بحفظ الجلسات التلقائية لمنع خطأ المسار
if not os.path.exists('sessions'):
    os.makedirs('sessions')

user_data = {}

# بدء البوت بالمعرفات الافتراضية المستقرة لمكتبة تليثون
bot = TelegramClient('bot_session', api_id=2040, api_hash='b18441a1ff42a3c1133b423b9473ef9d').start(bot_token=BOT_TOKEN)

def process_image_hash(photo_path):
    """تعديل مصفوفة البكسلات عشوائياً لكسر الهاش (MD5) لضمان السرعة والقصوى الفائقة بدون حظر"""
    try:
        img = Image.open(photo_path).convert("RGB").resize((500, 500))
        
        # هندسة لونية متغيرة ومكثفة لتوليد بصمة رقمية فريدة لكل أفتار مرفوع
        img = ImageEnhance.Brightness(img).enhance(random.uniform(0.88, 1.12))
        img = ImageEnhance.Contrast(img).enhance(random.uniform(0.90, 1.10))
        img = ImageEnhance.Color(img).enhance(random.uniform(0.95, 1.05))
        
        if random.choice([True, False]):
            img = img.filter(ImageFilter.SMOOTH_MORE)
            
        bio = BytesIO()
        bio.name = 'secure_avatar.jpg'
        img.save(bio, 'JPEG', quality=82)
        bio.seek(0)
        return bio
    except Exception:
        return photo_path # نظام الطوارئ لتفادي توقف البوت

@bot.on(events.NewMessage(pattern='/start'))
async def start(event):
    user_id = event.sender_id
    user_data[user_id] = {
        'step': 'api_id',
        'api_id': None,
        'api_hash': None,
        'phone': None,
        'client': None,
        'photos': [],
        'count': 0,
        'interval': 45, # القيمة الافتراضية الآمنة لخطط الرفع المكثف
        'running': False,
        'index': 0
    }
    await event.reply("⚙️ **مرحباً بك في مصنع تعتيق وتضخيم داتا الحسابات الخارقة.**\n\nأرسل الآن الـ **App api_id** الخاص بحسابك المستهدف:")

@bot.on(events.NewMessage())
async def handle(event):
    user_id = event.sender_id
    if user_id not in user_data:
        if event.message.text and event.message.text.startswith('/'):
            return
        await event.reply("⚠️ يرجى استخدام أمر /start لبدء عملية التجهيز.")
        return
    
    data = user_data[user_id]
    text = event.message.text.strip() if event.message.text else ""
    step = data['step']

    if step == 'api_id':
        try:
            data['api_id'] = int(text)
            data['step'] = 'api_hash'
            await event.reply("✅ تم حفظ الـ API ID.\nأرسل الآن الـ **App api_hash**:")
        except:
            await event.reply("❌ خطأ: الـ API ID يجب أن يتكون من أرقام فقط! أعد إرساله بشكل صحيح:")

    elif step == 'api_hash':
        data['api_hash'] = text
        data['step'] = 'phone'
        await event.reply("✅ تم حفظ الـ API Hash.\nأرسل الآن **رقم هاتف الحساب** مع رمز الدولة (مثال: `+964xxxxxxxx`):")

    elif step == 'phone':
        data['phone'] = text
        data['step'] = 'code'
        try:
            user_client = TelegramClient(f'sessions/user_{user_id}', data['api_id'], data['api_hash'])
            await user_client.connect()
            await user_client.send_code_request(text)
            data['client'] = user_client
            await event.reply("📩 أرسل الآن كود التحقق السري الذي وصلك داخل تطبيق تيليجرام الرسمي:")
        except Exception as e:
            await event.reply(f"❌ خطأ أثناء الاتصال بالرقم: {e}\n\nأعد المحاولة والمطابقة من البداية عبر /start")
            data['step'] = 'api_id'

    elif step == 'code':
        try:
            await data['client'].sign_in(data['phone'], text)
            data['step'] = 'photos'
            data['photos'] = []
            await event.reply("🔓 تم تسجيل الدخول بنجاح الجلسة بنجاح!\n\nقم الآن بإرسال الصور المتتالية (الصور السبعة الفخمة)، وعند الانتهاء اكتب كلمة: **تم**")
        except Exception as e:
            if 'password' in str(e).lower():
                data['step'] = '2fa'
                await event.reply("🔐 هذا الحساب محمي بالتحقق بخطوتين. أرسل الآن كلمة المرور الإضافية للحساب:")
            else:
                await event.reply(f"❌ كود خاطئ أو منتهي الصلاحية: {e}\n\nأعد تهيئة الجلسة عبر /start")
                data['step'] = 'api_id'

    elif step == '2fa':
        try:
            await data['client'].sign_in(password=text)
            data['step'] = 'photos'
            data['photos'] = []
            await event.reply("🔓 تم فك التشفير وتخطي الخطوتين بنجاح!\n\nقم الآن بإرسال الصور المتتالية، وعند الانتهاء اكتب كلمة: **تم**")
        except Exception as e:
            await event.reply(f"❌ كلمة المرور غير صحيحة: {e}\nأرسل كلمة المرور الصحيحة مجدداً:")

    elif step == 'photos':
        if text == 'تم':
            if len(data['photos']) == 0:
                await event.reply("⚠️ لم تقم بإرسال أي صور لحفظها! أرسل صورك أولاً ثم اكتب تم.")
                return
            data['step'] = 'count'
            await event.reply(f"✅ تم سحب وحفظ {len(data['photos'])} صورة أساسية في ذاكرة السيرفر بنجاح.\n\nأرسل الآن **عدد الأفتارات الكلي المطلوب ضخه** (مثال: `3000`):")
            return
        
        if event.message.photo:
            try:
                path = await event.message.download_media(file='sessions/')
                data['photos'].append(path)
                await event.reply(f"📥 تم استلام وحفظ الصورة رقم [{len(data['photos'])}]")
            except Exception as e:
                await event.reply(f"❌ خطأ في سحب الصورة: {e}")
        else:
            if not text.startswith('/'):
                await event.reply("ℹ️ يرجى إرسال صور حقيقية كـ وسائط، أو اكتب كلمة **تم** للانتقال للخطوة التالية.")

    elif step == 'count':
        try:
            data['count'] = int(text)
            data['step'] = 'interval'
            await event.reply(f"✅ تم ضبط الهدف الكلي: {data['count']} أفتار صمل.\n\nأرسل الآن **الفاصل الزمني بالثواني** (السرعة الموصى بها للأمان الفائق: `45` إلى `65` ثانية):")
        except:
            await event.reply("❌ خطأ: يرجى إرسال رقم صحيح فقط:")

    elif step == 'interval':
        try:
            data['interval'] = int(text)
            data['step'] = 'ready'
            await event.reply(f"""
👑 **المصنع جاهز للانطلاق الخارق وتدمير الفلود!**

📊 تفاصيل العملية الجاهزة:
• الصور المستلمة: {len(data['photos'])} صور
• الهدف الكلي المجدول: {data['count']} أفتار
• السرعة المحددة: {data['interval']} ثانية

◀️ للبدء أرسل الأمر: /start_add
🛑 للإيقاف أرسل الأمر: /stop
📈 لمتابعة الحالة أرسل: /status
            """)
        except:
            await event.reply("❌ يرجى إرسال رقم صحيح بالثواني:")

@bot.on(events.NewMessage(pattern='/start_add'))
async def start_add(event):
    user_id = event.sender_id
    if user_id not in user_data:
        await event.reply("⚠️ استخدم /start للبدء أولاً.")
        return
    
    data = user_data[user_id]
    if len(data['photos']) == 0 or data['count'] == 0:
        await event.reply("⚠️ البيانات غير مكتملة، أعد التهيئة عبر /start")
        return
    if data['running']:
        await event.reply("🚀 المصنع يعمل بنشاط في الخلفية ويقوم بالضخ الفائق حالياً!")
        return
    
    data['running'] = True
    data['index'] = 0
    await event.reply(f"⚡ انطلق المدفع البرمجي السحابي! جاري رفع {data['count']} أفتار مكسور الهاش كلياً كل {data['interval']} ثانية...")
    await add_loop(event, user_id)

async def add_loop(event, user_id):
    data = user_data[user_id]
    added = 0
    
    while added < data['count'] and data['running']:
        try:
            base_photo = data['photos'][data['index'] % len(data['photos'])]
            
            # معالجة فورية وتعديل البكسلات والألوان لكسر بصمة الصورة قبل الرفع
            processed_photo = process_image_hash(base_photo)
            
            # الرفع الفوري للسيرفر عبر الـ API المباشر لـ Telethon
            file = await data['client'].upload_file(processed_photo)
            await data['client'](UploadProfilePhotoRequest(fallback=False, file=file))
            
            added += 1
            data['index'] += 1
            
            # إرسال تحديث للـ شات كل 5 صور لمنع تراكم رسائل البوت وتحديث كاش المستخدم
            if added % 5 == 0 or added == data['count']:
                await event.reply(f"📈 مؤشر التقدم السحابي: [{added}/{data['count']}] أفتار محمي في أرشيف الحساب بنجاح.")
            
            # تكتيك الاستراحة المطور: خمول أمان 10 دقائق كل 30 صورة لتحديث كاش الجلسة وتضليل الرادارات
            if added % 30 == 0 and added < data['count']:
                sleep_time = random.randint(540, 660)
                await event.reply(f"💤 اكتملت دفعة الـ 30 صورة بنجاح. استراحة إنعاش للكاش لمدّة {sleep_time // 60} دقائق لتفادي الـ Silent Drop...")
                await asyncio.sleep(sleep_time)
            else:
                await asyncio.sleep(data['interval'])
                
        except errors.FloodWaitError as e:
            await event.reply(f"⚠️ رادار تيليجرام طلب التهدئة الحتمية! انتظار إجباري لـ {e.seconds} ثانية وسيقوم البوت بالاستئناف تلقائياً...")
            await asyncio.sleep(e.seconds)
        except Exception as e:
            await event.reply(f"❌ خطأ مؤقت أثناء معالجة الرفع: {e}\nجاري التجاوز الآمن والمحاولة مجدداً...")
            await asyncio.sleep(10)
            
    if data['running'] and added >= data['count']:
        await event.reply(f"🎉 أسطوري! اكتمل تحدي تضخيم الداتا لـ {data['count']} صورة بالكامل وبأعلى حصانة صمل.")
        # تنظيف فوري لملفات الميديا المؤقتة للحفاظ على مساحة السيرفر
        for p in data['photos']:
            try: os.remove(p)
            except: pass
