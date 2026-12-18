# NIGHT WALLET TESTNET — single-file version

## Файлы
- `app.py` — сервер и HTML-интерфейс в одном файле
- `requirements.txt` — зависимости
- `tonconnect-manifest.json` — manifest TonConnect

`index.html` и папка `static` больше не нужны.

## Важно
Это только учебная демонстрация TON Testnet. Реальные переводы и приём платежей отключены. Не вводите seed-фразу или приватные ключи.

## Запуск
Build command: `pip install -r requirements.txt`
Start command: `python app.py`

Перед использованием TonConnect замените `YOUR-RENDER-SERVICE.onrender.com` в `tonconnect-manifest.json` на реальный HTTPS-адрес вашего опубликованного сервиса. Для полноценной работы manifest должен быть доступен по `/tonconnect-manifest.json`.
