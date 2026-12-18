import os
import json
import logging
from contextlib import asynccontextmanager
from html import escape

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("night-wallet")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
PUBLIC_URL = os.getenv("RENDER_EXTERNAL_URL", "https://night-wallet.onrender.com").rstrip("/")
WEBHOOK_PATH = "/telegram-webhook"
WEBHOOK_URL = PUBLIC_URL + WEBHOOK_PATH
WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET", "").strip()

bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text="🌙 Открыть NIGHT WALLET",
                url=PUBLIC_URL + "/"
            )
        ]]
    )
    await message.answer(
        "🌙 <b>NIGHT WALLET</b>\n\n"
        "Добро пожаловать!\n"
        "Это тестовая версия TON-кошелька. "
        "Подключение кошелька доступно в тестовой сети.\n\n"
        "⚠️ Демоверсия не принимает и не отправляет реальные средства.",
        reply_markup=keyboard,
        parse_mode="HTML",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    if bot:
        try:
            kwargs = {"url": WEBHOOK_URL, "drop_pending_updates": True}
            if WEBHOOK_SECRET:
                kwargs["secret_token"] = WEBHOOK_SECRET
            await bot.set_webhook(**kwargs)
            log.info("Telegram webhook configured: %s", WEBHOOK_URL)
        except Exception:
            log.exception("Could not configure Telegram webhook")
    else:
        log.warning("BOT_TOKEN is not set; Telegram bot is disabled.")
    yield
    if bot:
        await bot.session.close()


app = FastAPI(title="NIGHT WALLET", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML


@app.get("/health")
async def health():
    return {"ok": True, "telegram_bot_configured": bool(bot)}


@app.get("/tonconnect-manifest.json")
async def tonconnect_manifest():
    return JSONResponse({
        "url": PUBLIC_URL,
        "name": "NIGHT WALLET",
        "iconUrl": PUBLIC_URL + "/wallet-icon.png",
        "termsOfUseUrl": PUBLIC_URL + "/",
        "privacyPolicyUrl": PUBLIC_URL + "/",
    })


@app.post(WEBHOOK_PATH)
async def telegram_webhook(request: Request):
    if not bot:
        raise HTTPException(status_code=503, detail="Telegram bot is not configured")

    if WEBHOOK_SECRET:
        supplied = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if supplied != WEBHOOK_SECRET:
            raise HTTPException(status_code=403, detail="Invalid webhook secret")

    try:
        payload = await request.json()
        update = Update.model_validate(payload, context={"bot": bot})
        await dp.feed_update(bot, update)
    except Exception:
        log.exception("Failed to process Telegram update")
        raise HTTPException(status_code=400, detail="Invalid Telegram update")

    return {"ok": True}


HTML = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#090812">
<title>NIGHT WALLET</title>
<script src="https://unpkg.com/@tonconnect/ui@2.3.0/dist/tonconnect-ui.min.js"></script>
<style>
:root{color-scheme:dark;--bg:#090812;--panel:#151222;--purple:#9b5cff;--muted:#a9a3bb}
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:radial-gradient(circle at 50% 0,#24133d 0,#090812 48%);color:#fff;font-family:Inter,Arial,sans-serif}
main{width:min(440px,100%);margin:0 auto;padding:28px 18px 40px}
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:28px}
.brand{font-weight:900;letter-spacing:2px;font-size:17px}.brand span{color:var(--purple)}
.pill{font-size:11px;color:#cbb6ff;border:1px solid #68449b;border-radius:20px;padding:7px 10px}
.hero{text-align:center;padding:24px 12px 28px}
.logo{width:88px;height:88px;margin:0 auto 17px;border-radius:26px;background:linear-gradient(145deg,#24113d,#090812);border:1px solid #7446a9;box-shadow:0 0 35px #8e42ff55;display:grid;place-items:center;font-size:48px;color:#c69cff}
h1{font-size:28px;letter-spacing:3px;margin:0 0 8px}.sub{color:var(--muted);font-size:13px}
.card{background:linear-gradient(145deg,#1b162b,#100e19);border:1px solid #302544;border-radius:22px;padding:21px;margin:14px 0;box-shadow:0 12px 35px #0005}
.caption{font-size:12px;color:var(--muted)}.balance{font-size:32px;font-weight:800;margin:9px 0 4px}.unit{font-size:14px;color:#c7a6ff}
.actions{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:18px}
.action{background:#211832;border:1px solid #4d356c;color:#eee;border-radius:14px;padding:13px 8px;text-align:center;font-size:13px}
.action.primary{background:linear-gradient(100deg,#7540bb,#9d54ec);border:0;color:white}
#ton-connect{display:flex;justify-content:center;margin:15px 0}
.address{font-size:12px;color:#d4c7e8;word-break:break-all;margin-top:12px}
.notice{font-size:12px;line-height:1.55;color:#c8bfd7;background:#171321;border:1px solid #332744;border-radius:14px;padding:13px;margin-top:16px}
footer{text-align:center;color:#716b7e;font-size:11px;margin-top:24px}
button{cursor:pointer}
</style>
</head>
<body>
<main>
<header><div class="brand">NIGHT <span>WALLET</span></div><div class="pill">TON TESTNET</div></header>
<section class="hero">
  <div class="logo">N</div>
  <h1>NIGHT WALLET</h1>
  <div class="sub">Твой тестовый TON-кошелёк</div>
</section>
<section class="card">
  <div class="caption">Тестовый баланс</div>
  <div class="balance" id="balance">— <span class="unit">TON</span></div>
  <div class="caption" id="status">Подключи кошелёк в тестовой сети</div>
  <div id="ton-connect"></div>
  <div class="address" id="address"></div>
  <div class="actions">
    <div class="action primary">↗ Отправить (скоро)</div>
    <div class="action">＋ Пополнить (тест)</div>
  </div>
</section>
<section class="notice">
  <b>⚠️ Тестовый режим</b><br>
  Это демонстрационный интерфейс. Реальные платежи, покупка криптовалюты,
  вывод и отправка средств отключены. Не отправляй сюда реальные деньги
  и никогда не сообщай кому-либо seed-фразу или приватный ключ.
</section>
<footer>© NIGHT WALLET · TESTNET DEMO</footer>
</main>
<script>
(async function(){
  const statusEl=document.getElementById('status');
  const addressEl=document.getElementById('address');
  const balanceEl=document.getElementById('balance');
  if(!window.TON_CONNECT_UI){
    statusEl.textContent='Не удалось загрузить TonConnect. Обнови страницу.';
    return;
  }
  const tonConnectUI=new TON_CONNECT_UI.TonConnectUI({
    manifestUrl:window.location.origin+'/tonconnect-manifest.json',
    buttonRootId:'ton-connect',
    network:'-3'
  });
  tonConnectUI.onStatusChange(async wallet=>{
    if(!wallet){
      statusEl.textContent='Подключи кошелёк в тестовой сети';
      addressEl.textContent='';
      balanceEl.innerHTML='— <span class="unit">TON</span>';
      return;
    }
    const address=wallet.account.address;
    addressEl.textContent='Адрес: '+address;
    statusEl.textContent='Кошелёк подключён · TESTNET';
    try{
      const response=await fetch('https://testnet.tonapi.io/v2/accounts/'+encodeURIComponent(address));
      if(!response.ok) throw new Error('balance unavailable');
      const data=await response.json();
      const ton=(Number(data.balance||0)/1e9).toFixed(4);
      balanceEl.innerHTML=ton+' <span class="unit">TON</span>';
    }catch(e){
      balanceEl.innerHTML='— <span class="unit">TON</span>';
      statusEl.textContent='Подключено. Баланс тестовой сети временно недоступен.';
    }
  });
})();
</script>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
