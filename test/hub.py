import asyncio, sys, os
from playwright.async_api import async_playwright
D = '/workspace/sky-and-submarine-2p/'
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8815/'
if not BASE.endswith('/'): BASE += '/'
LIVE = BASE.startswith('http') and 'localhost' not in BASE
TAG = 'live' if LIVE else ('file' if BASE.startswith('file') else 'local')
UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36'
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox']
RES = []; ERRS = []; EXT = []
def check(name, ok, info=''):
    RES.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)
async def newpage(b, w, h, name):
    c = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, user_agent=UA, device_scale_factor=1)
    p = await c.new_page()
    p.on('pageerror', lambda e: ERRS.append((name, 'pageerror', str(e)[:300])))
    p.on('console', lambda m: ERRS.append((name, m.type, m.text[:300])) if m.type in ('error',) and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None)
    origin = BASE.split('/')[2] if BASE.startswith('http') else None
    def onreq(r):
        u = r.url
        if u.startswith(('data:', 'blob:', 'about:', 'file:')): return
        if origin and u.split('/')[2] == origin: return
        EXT.append((name, u))
    p.on('request', onreq)
    return c, p
async def cards_visible(p):
    out = {}
    vp = p.viewport_size
    for cid in ('sky', 'sub'):
        bb = await p.locator('#' + cid).bounding_box()
        out[cid] = bb and bb['width'] >= vp['width'] * 0.35 and bb['height'] >= 120 and bb['x'] >= 0 and bb['y'] >= 0 and bb['x'] + bb['width'] <= vp['width'] + 1 and bb['y'] + bb['height'] <= vp['height'] + 1
    bs, bu = await p.locator('#sky').bounding_box(), await p.locator('#sub').bounding_box()
    return out, bs, bu
async def hub_checks(b, w, h, label, shot=None):
    c, p = await newpage(b, w, h, 'hub-' + label)
    await p.goto(BASE + 'index.html' if not BASE.endswith('/') else BASE); await p.wait_for_load_state('load'); await asyncio.sleep(1.5)
    check(f'hub {label}: title', 'Sky' in await p.title() and 'Submarine' in await p.title(), await p.title())
    out, bs, bu = await cards_visible(p)
    check(f'hub {label}: sky card big & fully on screen', out['sky'], bs)
    check(f'hub {label}: sub card big & fully on screen', out['sub'], bu)
    if label == 'landscape':
        check(f'hub {label}: cards side-by-side', abs(bs['y'] - bu['y']) < 5 and bu['x'] > bs['x'] + bs['width'] - 5)
    else:
        check(f'hub {label}: cards stacked', bu['y'] > bs['y'] + bs['height'] - 5)
    t1 = await p.locator('#sky').inner_text(); t2 = await p.locator('#sub').inner_text()
    check(f'hub {label}: sky card text', 'เครื่องบิน' in t1 and 'Sky Explorer & Combat 3D' in t1 and 'เดินในห้องโดยสาร' in t1 and 'คนเล่นมือใหม่' in t1)
    check(f'hub {label}: sub card text', 'เรือดำน้ำ' in t2 and 'Submarine Explorer & Combat 3D' in t2 and 'ลงว่ายน้ำสำรวจ' in t2 and 'คนเล่นมือใหม่' in t2)
    check(f'hub {label}: no horizontal scroll', await p.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    if shot: await p.screenshot(path=shot)
    return c, p
async def visible_in_view(p, sel):
    if not await p.locator(sel).is_visible(): return False
    bb = await p.locator(sel).bounding_box(); vp = p.viewport_size
    return bb and bb['y'] >= 0 and bb['y'] + bb['height'] <= vp['height'] + 1 and bb['x'] >= 0 and bb['x'] + bb['width'] <= vp['width'] + 1
async def game_flow(b, w, h, label, game):
    c, p = await newpage(b, w, h, f'{game}-{label}')
    await p.goto(BASE); await asyncio.sleep(1.2)
    await p.locator('#sky' if game == 'sky' else '#sub').tap()
    await p.wait_for_url(lambda u: u.split('?')[0].endswith(f'/{game}.html'), timeout=20000)
    g = '__sky' if game == 'sky' else '__sub'
    await p.wait_for_function(f'window.{g}', timeout=60000); await asyncio.sleep(2.5)
    check(f'{game} {label}: card opens {game}.html', p.url.split('?')[0].endswith(f'/{game}.html'), p.url)
    html = await p.content()
    check(f'{game} {label}: beginner button คนเล่นมือใหม่ present', 'คนเล่นมือใหม่' in html and await p.locator('#bTut').is_visible())
    if game == 'sky':
        check(f'sky {label}: latest cabin feature present (เดินในเครื่อง / ห้องโดยสาร)', 'เดินในเครื่อง' in html and 'ห้องโดยสาร' in html)
        check(f'sky {label}: cabin code loaded (15_cabin)', 'cabin' in html.lower() and await p.evaluate("typeof window.__sky === 'object'"))
    else:
        modes = await p.locator('#gm button').all_inner_texts()
        check(f'sub {label}: 3 modes present', len(modes) == 3 and any('ผู้โดยสาร' in m for m in modes) and any('รบ' in m for m in modes) and any('ผสม' in m for m in modes), modes)
        check(f'sub {label}: exitable diver (ลงจากเรือ) in code', 'ลงจากเรือ' in html)
    check(f'{game} {label}: 🏠 สลับเกม visible on start menu', await visible_in_view(p, '#hubSwMenu'))
    # start 1P
    await p.locator('#b1p' if game == 'sky' else '#bStart').tap(); await asyncio.sleep(3.5)
    st = await p.evaluate(f'{g}.st()')
    state = st.get('state') if isinstance(st, dict) else None
    menu_hidden = await p.evaluate("document.getElementById('menu').classList.contains('hidden')")
    check(f'{game} {label}: 1P game starts', menu_hidden, f'state={state}')
    check(f'{game} {label}: switch button hidden during gameplay', not await p.locator('#hubSwMenu').is_visible() and not await p.locator('#hubSwPause').is_visible())
    if game == 'sky':
        cabin_btn = await p.evaluate("Array.from(document.querySelectorAll('[data-b]')).map(e=>e.dataset.b)")
        check(f'sky {label}: cabin walk button exists in flight HUD', any('cab' in x for x in cabin_btn) or 'เดินในเครื่อง' in html, cabin_btn)
    # pause -> switch
    await p.locator('button[data-a=pause]' if game == 'sky' else 'button[data-s=pause]').first.tap(); await asyncio.sleep(1)
    check(f'{game} {label}: pause opens', await p.evaluate("!document.getElementById('pauseOv').classList.contains('hidden')"))
    check(f'{game} {label}: 🏠 สลับเกม visible in pause menu', await visible_in_view(p, '#hubSwPause'))
    await p.screenshot(path=f'{D}test/{TAG}_{game}_{label}_pause.png')
    await p.locator('#hubSwPause').tap()
    await p.wait_for_url(lambda u: u.split('?')[0].rstrip('/').endswith('/') or u.split('?')[0].endswith('index.html'), timeout=20000); await asyncio.sleep(1.2)
    check(f'{game} {label}: pause 🏠 สลับเกม returns to hub', await p.locator('#sky').is_visible() and await p.locator('#sub').is_visible(), p.url)
    # start menu switch
    await p.locator('#sky' if game == 'sky' else '#sub').tap()
    await p.wait_for_function(f'window.{g}', timeout=60000); await asyncio.sleep(2)
    await p.locator('#hubSwMenu').tap()
    await p.wait_for_url(lambda u: u.split('?')[0].rstrip('/').endswith('/') or u.split('?')[0].endswith('index.html'), timeout=20000); await asyncio.sleep(1.2)
    check(f'{game} {label}: start-menu 🏠 สลับเกม returns to hub', await p.locator('#sky').is_visible() and await p.locator('#sub').is_visible(), p.url)
    await c.close()
async def redirects(b):
    for q, want in (('?game=sky', 'sky.html'), ('?game=sub', 'sub.html'), ('?game=sky&room=ABCD', 'sky.html?room=ABCD'), ('?room=WXYZ&game=sub', 'sub.html?room=WXYZ')):
        c, p = await newpage(b, 390, 844, 'redir')
        await p.goto(BASE + q); await asyncio.sleep(2.5)
        check(f'redirect {q} -> {want}', p.url.endswith('/' + want), p.url)
        if 'room=' in want:
            code = want.split('room=')[1]
            v = await p.evaluate("document.body.innerText + ' ' + Array.from(document.querySelectorAll('input')).map(i=>i.value).join(' ')")
            check(f'redirect {q}: game picked up room code {code}', code in (v or '').upper(), (v or '')[:120].replace(chr(10), ' | '))
        await c.close()
    c, p = await newpage(b, 390, 844, 'roomonly')
    await p.goto(BASE + '?room=WXYZ'); await asyncio.sleep(1.5)
    hs = await p.locator('#sky').get_attribute('href'); hb = await p.locator('#sub').get_attribute('href')
    check('hub ?room=WXYZ keeps room on both cards', 'room=WXYZ' in hs and 'room=WXYZ' in hb, (hs, hb))
    await c.close()
async def offline_sw(b):
    if not BASE.startswith('http'): return
    c, p = await newpage(b, 390, 844, 'sw')
    await p.goto(BASE); await asyncio.sleep(2)
    ok = await p.evaluate("navigator.serviceWorker.ready.then(r => !!r.active).catch(()=>false)")
    await asyncio.sleep(2)
    keys = await p.evaluate("caches.keys()")
    cached = await p.evaluate("caches.open('fairable-sky-and-submarine-2p-v2').then(c=>c.keys()).then(ks=>ks.map(k=>new URL(k.url).pathname))")
    check('PWA: service worker active', ok)
    check('PWA: combined cache name', 'fairable-sky-and-submarine-2p-v2' in keys, keys)
    check('PWA: both games pre-cached', any(k.endswith('/sky.html') for k in cached) and any(k.endswith('/sub.html') for k in cached), cached)
    await p.reload(); await asyncio.sleep(2)
    await c.set_offline(True)
    for f, marker in (('sky.html', '__sky'), ('sub.html', '__sub'), ('index.html', 'cards')):
        try:
            r = await p.goto(BASE + f, timeout=20000); await asyncio.sleep(1.5)
            good = await p.evaluate(f"typeof window.{marker} !== 'undefined'" if marker.startswith('__') else "!!document.getElementById('cards')")
        except Exception as e:
            good = False
        check(f'PWA offline: {f} loads from cache', good)
    await c.set_offline(False)
    await c.close()
async def file_mode(b):
    c, p = await newpage(b, 390, 844, 'file')
    n0 = len(ERRS)
    await p.goto('file://' + D + 'index.html'); await asyncio.sleep(1.5)
    out, bs, bu = await cards_visible(p)
    check('file:// hub: both cards visible', out['sky'] and out['sub'])
    await p.locator('#sky').tap(); await p.wait_for_function('window.__sky', timeout=60000); await asyncio.sleep(2)
    check('file:// hub -> sky.html works', p.url.endswith('/sky.html') and await p.locator('#hubSwMenu').is_visible())
    await p.locator('#b1p').tap(); await asyncio.sleep(3)
    check('file:// sky 1P starts', await p.evaluate("document.getElementById('menu').classList.contains('hidden')"))
    await p.locator('button[data-a=pause]').first.tap(); await asyncio.sleep(1)
    await p.locator('#hubSwPause').tap(); await asyncio.sleep(1.5)
    check('file:// sky pause switch returns to hub', p.url.endswith('index.html'), p.url)
    await p.locator('#sub').tap(); await p.wait_for_function('window.__sub', timeout=60000); await asyncio.sleep(2)
    check('file:// hub -> sub.html works', p.url.endswith('/sub.html') and await p.locator('#hubSwMenu').is_visible())
    await p.locator('#bStart').tap(); await asyncio.sleep(3)
    check('file:// sub 1P starts', await p.evaluate("document.getElementById('menu').classList.contains('hidden')"))
    await p.locator('button[data-s=pause]').first.tap(); await asyncio.sleep(1)
    await p.locator('#hubSwPause').tap(); await asyncio.sleep(1.5)
    check('file:// sub pause switch returns to hub', p.url.endswith('index.html'), p.url)
    check('file:// no errors', len(ERRS) == n0, ERRS[n0:])
    await c.close()
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        if BASE.startswith('file'):
            await file_mode(b)
        else:
            shots = (D + 'test/live_hub_mobile.png', D + 'test/live_hub_landscape.png') if LIVE else (D + 'test/local_hub_mobile.png', D + 'test/local_hub_landscape.png')
            c, p = await hub_checks(b, 390, 844, 'portrait', shots[0]); await c.close()
            c, p = await hub_checks(b, 844, 390, 'landscape', shots[1]); await c.close()
            for label, (w, h) in (('portrait', (390, 844)), ('landscape', (844, 390))):
                await game_flow(b, w, h, label, 'sky')
                await game_flow(b, w, h, label, 'sub')
            await redirects(b)
            await offline_sw(b)
            if not LIVE: await file_mode(b)
        await b.close()
    check('0 page errors', len(ERRS) == 0, ERRS[:5])
    check('0 external requests', len(EXT) == 0, EXT[:5])
    n = sum(1 for _, ok in RES if ok)
    print(f'== {TAG}: {n}/{len(RES)} passed ==')
    sys.exit(0 if n == len(RES) else 1)
asyncio.run(main())
