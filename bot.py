import os, json, sqlite3, logging
from datetime import datetime
from zoneinfo import ZoneInfo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TZ=ZoneInfo('Asia/Tashkent')
DATA=json.load(open('school_schedule.json',encoding='utf-8'))
DB='bot.sqlite3'
logging.basicConfig(level=logging.INFO)

DAY_CODES={'Dushanba':'Du','Seshanba':'Se','Chorshanba':'Ch','Payshanba':'Pa','Juma':'Ju','Shanba':'Sh'}
DAY_ORDER=list(DAY_CODES)

def db():
 c=sqlite3.connect(DB); c.execute('CREATE TABLE IF NOT EXISTS users (tg_id INTEGER PRIMARY KEY, teacher TEXT)'); c.execute('CREATE TABLE IF NOT EXISTS attendance (id INTEGER PRIMARY KEY AUTOINCREMENT,tg_id INTEGER,teacher TEXT,action TEXT,lesson TEXT,stamp TEXT)'); c.commit(); return c

def get_teacher(tg_id):
 c=db(); row=c.execute('SELECT teacher FROM users WHERE tg_id=?',(tg_id,)).fetchone(); c.close(); return row[0] if row else None

def set_teacher(tg_id,name):
 c=db(); c.execute('INSERT OR REPLACE INTO users(tg_id,teacher) VALUES(?,?)',(tg_id,name)); c.commit(); c.close()

def teacher_lessons(name,day=None):
 out=[]
 for l in DATA['lessons']:
  if name in l['teachers'] and (day is None or l['day']==day): out.append(l)
 return sorted(out,key=lambda x:(DAY_ORDER.index(x['day']),x['period']))

def day_keyboard():
 return InlineKeyboardMarkup([[InlineKeyboardButton(d,callback_data='day:'+d) for d in DAY_ORDER[:3]], [InlineKeyboardButton(d,callback_data='day:'+d) for d in DAY_ORDER[3:]]])

def lesson_text(name,day):
 items=teacher_lessons(name,day)
 if not items: return f'📅 {day}\n\nБу кун сизда дарс йўқ.'
 lines=[f'📅 {day} — {name}\n']
 for l in items:
  lines.append(f"\n🕒 {l['period']}-дарс: {l['start']}–{l['end']}\n📘 {l['class']} | {l['subject']}")
 now=datetime.now(TZ).strftime('%H:%M')
 upcoming=next((l for l in items if l['start']>now),None)
 if day==datetime.now(TZ).strftime('%A') and upcoming:
  lines.append(f"\n\n⏳ Кейинги дарс: {upcoming['start']} ({upcoming['class']}, {upcoming['subject']})")
 return ''.join(lines)

def today_name():
 return {0:'Dushanba',1:'Seshanba',2:'Chorshanba',3:'Payshanba',4:'Juma',5:'Shanba',6:'Yakshanba'}[datetime.now(TZ).weekday()]

async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):
 teacher=get_teacher(update.effective_user.id)
 if teacher:
  await update.message.reply_text(f'Ассалому алайкум, {teacher}!\nМеню:',reply_markup=menu())
 else:
  await update.message.reply_text('Ассалому алайкум! Ўқитувчи исм-фамилиянгиз ёки жадвалдаги қисқа исмингизни ёзинг. Масалан: Karimova G')

def menu():
 return InlineKeyboardMarkup([[InlineKeyboardButton('📅 Бугунги дарслар',callback_data='today')],[InlineKeyboardButton('🗓 Ҳафталик жадвал',callback_data='week')],[InlineKeyboardButton('⏰ Дарсга кирдим',callback_data='in'),InlineKeyboardButton('🚪 Дарсдан чиқдим',callback_data='out')],[InlineKeyboardButton('👤 Ўқитувчини алмаштириш',callback_data='change')]])

async def text_handler(update:Update,context:ContextTypes.DEFAULT_TYPE):
 query=update.message.text.strip().lower()
 found=[t for t in DATA['teachers'] if query in t.lower()]
 if not found:
  await update.message.reply_text('Исм топилмади. Жадвалдаги қисқа исмни текшириб қайта юборинг.'); return
 if len(found)==1:
  set_teacher(update.effective_user.id,found[0]); await update.message.reply_text(f'✅ Сиз {found[0]} сифатида танландингиз.',reply_markup=menu()); return
 buttons=[[InlineKeyboardButton(t,callback_data='teacher:'+t)] for t in found]
 await update.message.reply_text('Қайси ўқитувчи эканингизни танланг:',reply_markup=InlineKeyboardMarkup(buttons))

async def callback(update:Update,context:ContextTypes.DEFAULT_TYPE):
 q=update.callback_query; await q.answer(); tg=q.from_user.id; teacher=get_teacher(tg); data=q.data
 if data.startswith('teacher:'):
  teacher=data[8:]; set_teacher(tg,teacher); await q.edit_message_text(f'✅ {teacher} танланди.'); await q.message.reply_text('Меню:',reply_markup=menu()); return
 if data=='change':
  c=db(); c.execute('DELETE FROM users WHERE tg_id=?',(tg,)); c.commit(); c.close(); await q.message.reply_text('Янги ўқитувчи исмини ёзинг.'); return
 if not teacher:
  await q.message.reply_text('Аввал /start орқали рўйхатдан ўтинг.'); return
 if data=='today':
  d=today_name(); await q.message.reply_text(lesson_text(teacher,d),reply_markup=menu()); return
 if data=='week':
  await q.message.reply_text('Ҳафта кунларини танланг:',reply_markup=day_keyboard()); return
 if data.startswith('day:'):
  await q.message.reply_text(lesson_text(teacher,data[4:]),reply_markup=day_keyboard()); return
 if data in ('in','out'):
  now=datetime.now(TZ); d=today_name(); current=next((l for l in teacher_lessons(teacher,d) if l['start']<=now.strftime('%H:%M')<=l['end']),None)
  lesson=f"{current['class']} {current['subject']} ({current['period']}-дарс)" if current else 'Жадвалда ҳозирги вақтга мос дарс топилмади'
  action='КИРДИ' if data=='in' else 'ЧИҚДИ'; stamp=now.strftime('%Y-%m-%d %H:%M:%S')
  c=db(); c.execute('INSERT INTO attendance(tg_id,teacher,action,lesson,stamp) VALUES(?,?,?,?,?)',(tg,teacher,action,lesson,stamp)); c.commit(); c.close()
  await q.message.reply_text(f'📝 Қайд қилинди: {action}\n👤 {teacher}\n📚 {lesson}\n🕒 {stamp}',reply_markup=menu())

async def report(update:Update,context:ContextTypes.DEFAULT_TYPE):
 admin_ids=set(x.strip() for x in os.getenv('ADMIN_IDS','').split(',') if x.strip())
 if str(update.effective_user.id) not in admin_ids:
  await update.message.reply_text('Бу буйруқ администратор учун.'); return
 c=db(); rows=c.execute('SELECT teacher,action,lesson,stamp FROM attendance ORDER BY id DESC LIMIT 40').fetchall(); c.close()
 if not rows: await update.message.reply_text('Ҳозирча қайдлар йўқ.'); return
 await update.message.reply_text('📋 Давомат қайдлари (сўнгги 40 та):\n\n'+'\n'.join(f'{r[3]} | {r[0]} | {r[1]} | {r[2]}' for r in rows))

async def help_cmd(update:Update,context:ContextTypes.DEFAULT_TYPE):
 await update.message.reply_text('Буйруқлар:\n/start — бошлаш\n/report — администратор давомат ҳисоботи\n\nМенюдан бугунги/ҳафталик жадвални кўриш ва кириш-чиқишни қайд этиш мумкин.')

if __name__=='__main__':
 token=os.getenv('BOT_TOKEN')
 if not token: raise SystemExit('BOT_TOKEN environment variable is not set')
 app=Application.builder().token(token).build()
 app.add_handler(CommandHandler('start',start)); app.add_handler(CommandHandler('help',help_cmd)); app.add_handler(CommandHandler('report',report))
 app.add_handler(CallbackQueryHandler(callback)); app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,text_handler))
 print('Bot running...'); app.run_polling()
