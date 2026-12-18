import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

app = FastAPI(title="NIGHT WALLET TESTNET")

HTML = r"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NIGHT WALLET TESTNET</title>
  <script src="https://unpkg.com/@tonconnect/ui@2.3.0/dist/tonconnect-ui.min.js"></script>
  <style>
    *{box-sizing:border-box} body{margin:0;background:#090b12;color:#f4f5fb;font-family:Arial,sans-serif;padding:24px}
    .wrap{max-width:520px;margin:35px auto}.card{background:#141824;border:1px solid #252c3d;border-radius:22px;padding:22px;margin:14px 0}
    h1{letter-spacing:2px;margin:0 0 6px;font-size:26px}.muted{color:#9ba4b8;font-size:14px}
    .balance{font-size:34px;font-weight:700;margin:18px 0 4px}.pill{display:inline-block;background:#153b32;color:#7df0c0;padding:7px 11px;border-radius:30px;font-size:12px}
    button,input{width:100%;padding:14px;border-radius:12px;border:1px solid #30394d;background:#0d111b;color:white;font-size:15px;margin-top:10px}
    button{background:#7258f5;border:0;font-weight:700;cursor:pointer}button.secondary{background:#252d40}
    .notice{font-size:13px;line-height:1.5;color:#bac2d2}.row{display:flex;gap:10px}.row>*{flex:1}
    ul{padding-left:20px;color:#bac2d2;font-size:13px;line-height:1.6}
  </style>
</head>
<body>
<div class="wrap">
  <div class="card">
    <h1>NIGHT WALLET</h1><div class="muted">Учебный кошелёк TON Testnet</div>
    <p><span class="pill">TESTNET • DEMO</span></p>
    <div class="muted">Баланс подключённого кошелька</div>
    <div class="balance" id="balance">— TON</div>
    <div class="muted" id="address">Кошелёк не подключён</div>
    <div id="ton-connect"></div>
  </div>
  <div class="card">
    <h3>Демонстрация перевода</h3>
    <input id="recipient" placeholder="Адрес получателя (только для демонстрации)">
    <input id="amount" type="number" min="0" step="0.01" placeholder="Сумма TON">
    <button onclick="demoTransfer()">Проверить расчёт комиссии</button>
    <p class="notice" id="result">Реальная отправка транзакций отключена. Никакие средства не списываются.</p>
  </div>
  <div class="card">
    <h3>История демонстраций</h3>
    <div class="notice" id="history">Пока пусто.</div>
  </div>
  <div class="card">
    <h3>Важно</h3>
    <p class="notice">Это тестовый интерфейс. Он не принимает платежи, не хранит средства и не отправляет транзакции. Не вводите seed-фразу или приватные ключи.</p>
  </div>
</div>
<script>
const TESTNET_CHAIN = "-3";
let walletAddress = null;
const connectUI = new TON_CONNECT_UI.TonConnectUI({
  manifestUrl: window.location.origin + "/tonconnect-manifest.json",
  buttonRootId: "ton-connect"
});
connectUI.onStatusChange(async wallet => {
  if (!wallet) {
    walletAddress = null;
    document.getElementById("address").textContent = "Кошелёк не подключён";
    document.getElementById("balance").textContent = "— TON";
    return;
  }
  if (wallet.account.chain !== TESTNET_CHAIN) {
    document.getElementById("address").textContent = "Выбран не TON Testnet. Отключите кошелёк и выберите Testnet.";
    walletAddress = null;
    return;
  }
  walletAddress = wallet.account.address;
  document.getElementById("address").textContent = walletAddress;
  try {
    const r = await fetch("https://testnet.tonapi.io/v2/accounts/" + encodeURIComponent(walletAddress));
    if (!r.ok) throw new Error("balance unavailable");
    const data = await r.json();
    document.getElementById("balance").textContent = (Number(data.balance || 0) / 1e9).toFixed(4) + " TON";
  } catch(e) {
    document.getElementById("balance").textContent = "Не удалось получить баланс";
  }
});
function demoTransfer() {
  const recipient = document.getElementById("recipient").value.trim();
  const amount = Number(document.getElementById("amount").value);
  const out = document.getElementById("result");
  if (!walletAddress) { out.textContent = "Сначала подключите TON Testnet кошелёк."; return; }
  if (!recipient || !Number.isFinite(amount) || amount <= 0) { out.textContent = "Введите адрес получателя и положительную сумму."; return; }
  const fee = amount * 0.01;
  const item = new Date().toLocaleString("ru-RU") + " — демонстрация: " + amount + " TON, условная комиссия 1% (" + fee.toFixed(4) + " TON). Перевод не отправлен.";
  const old = JSON.parse(localStorage.getItem("nightWalletDemoHistory") || "[]");
  old.unshift(item); localStorage.setItem("nightWalletDemoHistory", JSON.stringify(old.slice(0,10)));
  out.textContent = "Демонстрационный расчёт: комиссия " + fee.toFixed(4) + " TON. Реальная транзакция НЕ отправлена.";
  renderHistory();
}
function renderHistory() {
  const items = JSON.parse(localStorage.getItem("nightWalletDemoHistory") || "[]");
  document.getElementById("history").textContent = items.length ? items.join(" | ") : "Пока пусто.";
}
renderHistory();
</script>
</body></html>"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.get("/health")
async def health():
    return JSONResponse({"ok": True, "mode": "TON testnet demo"})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
