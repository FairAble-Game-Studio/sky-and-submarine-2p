# ✈️🌊 Sky & Submarine 3D (2P) — เกม 2 in 1

**เล่นเลย / Play:** https://fairable-game-studio.github.io/sky-and-submarine-2p/

เปิดเว็บแล้วจะเจอการ์ดใหญ่ 2 ใบให้เลือก:
- **✈️ เครื่องบิน — Sky Explorer & Combat 3D** (เวอร์ชันล่าสุด: 🚶 เดินในห้องโดยสาร, 🤖 ออโต้ไพลอต, 🪂 กระโดดร่มดีดตัว, 🎓 คนเล่นมือใหม่ 7 ขั้น)
- **🌊 เรือดำน้ำ — Submarine Explorer & Combat 3D** (3 โหมด, 5 มหาสมุทร, 6 เรือดำน้ำ, 🤿 ลงว่ายน้ำสำรวจ, 🎓 คนเล่นมือใหม่ 6 ขั้น)

ในแต่ละเกมมีปุ่ม **🏠 สลับเกม** ที่หน้าเมนูเริ่มและเมนูหยุดเกม (⏸) เพื่อกลับไปหน้าเลือกเกม

ลิงก์ลัด: `?game=sky` หรือ `?game=sub` เปิดเกมนั้นทันที และส่งต่อ `?room=CODE` สำหรับห้องออนไลน์
ถ้าเปิดลิงก์แบบ `?room=CODE` อย่างเดียว การ์ดทั้งสองจะพารหัสห้องไปด้วย แล้วเลือกเกมของห้องนั้นได้เลย

## English
One web app with both games. The start page shows two big cards — Sky Explorer & Combat 3D (latest, with the walkable passenger cabin and beginner tutorial) and Submarine Explorer & Combat 3D. Tap a card to play; use **🏠 สลับเกม** (Switch game) on the game's start menu or pause menu to return to the chooser.

## Files
- `index.html` — 2-choice launcher (Thai + English, portrait & landscape, no external requests)
- `sky.html` — Sky Explorer & Combat 3D (copied from the latest build + switch-game button only)
- `sub.html` — Submarine Explorer & Combat 3D (copied from the latest build + switch-game button only)
- `sw.js`, `manifest.json`, `icon-192.png`, `icon-512.png` — offline PWA; installing once caches both games
- Works offline, including opening `index.html` directly via `file://`

## Test
`python3 test/hub.py` (local) · `python3 test/hub.py https://fairable-game-studio.github.io/sky-and-submarine-2p/` (live)
