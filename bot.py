import smtplib, time, json, os, urllib.request, urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header

BOT_TOKEN = "8661454541:AAGnFrTodf2jPPqCwHWpEDfyqb8Y1Q0FgSo"
SENDER_EMAIL = "vlad197vg@yandex.ru"
SENDER_PASS = "dngtuylenfrqumqf"
YOUR_TG = "@GlokVlad"
YOUR_NAME = "Владислав"
DELAY = 7
SUBJECT = "Telegram-бот для вашего заведения — приём заказов 24/7"
BODY = """Здравствуйте!\n\nМеня зовут Владислав, разрабатываю Telegram-боты для кафе и ресторанов Екатеринбурга.\n\nПредлагаю бота который:\n• Принимает заказы 24/7\n• Отправляет меню и акции\n• Уведомляет вас о каждом заказе\n\nСтоимость: от 35$ (оплата картой или USDT)\nНастройка: 1 день\n\nПишите: @GlokVlad"""
DATA_FILE = "data.json"

def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f: return json.load(f)
    return {"contacts":[],"sent":[],"errors":[],"paused":True,"chat_id":None}

def save(d):
    with open(DATA_FILE,"w") as f: json.dump(d,f,ensure_ascii=False)

def send_email(to):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"{Header(YOUR_NAME,'utf-8')} <{SENDER_EMAIL}>"
        msg['To'] = to
        msg['Subject'] = Header(SUBJECT,'utf-8')
        msg.attach(MIMEText(BODY,'plain','utf-8'))
        s = smtplib.SMTP_SSL('smtp.yandex.ru',465)
        s.login(SENDER_EMAIL,SENDER_PASS)
        s.sendmail(SENDER_EMAIL,to,msg.as_string())
        s.quit()
        return True,None
    except Exception as e: return False,str(e)

def tg(method,params=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    data = urllib.parse.urlencode(params).encode() if params else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url,data),timeout=30) as r:
            return json.loads(r.read().decode())
    except: return {}

def msg(chat_id,text):
    tg("sendMessage",{"chat_id":chat_id,"text":text,"parse_mode":"HTML"})

def handle(chat_id,text,d):
    text=text.strip()
    if text=="/start":
        msg(chat_id,"👋 <b>Привет Владислав!</b>\n\n/add email — добавить email\n/list — список\n/start_send — начать рассылку\n/stop — стоп\n/stats — статистика")
        d["chat_id"]=chat_id; save(d)
    elif text.startswith("/add "):
        emails=[e.strip() for e in text[5:].replace(","," ").split() if "@" in e]
        added=sum(1 for e in emails if e not in d["contacts"] and not d["contacts"].append(e))
        save(d); msg(chat_id,f"✅ Добавлено: {added}\nВсего: {len(d['contacts'])}")
    elif text=="/list":
        msg(chat_id,"📋 "+("\n".join(d["contacts"][:20]) if d["contacts"] else "Пусто"))
    elif text=="/stats":
        msg(chat_id,f"📊 Очередь: {len(d['contacts'])}\n✅ Отправлено: {len(d['sent'])}\n❌ Ошибок: {len(d['errors'])}")
    elif text=="/stop":
        d["paused"]=True; save(d); msg(
