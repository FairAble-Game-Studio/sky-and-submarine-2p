from PIL import Image, ImageDraw
def icon(S):
    k = S / 512
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # background: sky top, ocean bottom, rounded square
    bg = Image.new('RGBA', (S, S))
    bd = ImageDraw.Draw(bg)
    for y in range(S):
        t = y / S
        if t < 0.5:
            u = t / 0.5; c = (int(90 + 40*u), int(200 + 20*u), 255)
        else:
            u = (t - 0.5) / 0.5; c = (int(14 - 8*u), int(100 - 70*u), int(180 - 110*u))
        bd.line([(0, y), (S, y)], fill=c + (255,))
    mask = Image.new('L', (S, S), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, S-1, S-1], radius=int(100*k), fill=255)
    im.paste(bg, (0, 0), mask)
    d = ImageDraw.Draw(im)
    # sun
    d.ellipse([int(380*k), int(40*k), int(460*k), int(120*k)], fill=(255, 220, 80, 255))
    # wave line
    pts = [(x, int((256 + 10 * __import__('math').sin(x / S * 12.5)) * k)) for x in range(0, S+1, 4)]
    d.line(pts, fill=(255, 255, 255, 200), width=max(2, int(8*k)))
    # airplane (top half)
    def P(pts): return [(x*k, y*k) for x, y in pts]
    d.polygon(P([(70,150),(400,140),(450,165),(400,190),(70,180)]), fill=(255,255,255,255), outline=(20,60,110,255))
    d.polygon(P([(400,140),(450,165),(400,190)]), fill=(255,90,90,255))
    d.polygon(P([(110,150),(80,70),(115,70),(170,148)]), fill=(255,210,60,255))
    d.polygon(P([(230,155),(170,85),(210,85),(300,153)]), fill=(225,240,255,255))
    d.polygon(P([(230,178),(180,240),(220,240),(300,180)]), fill=(205,228,250,255))
    for x in range(200, 390, 36): d.ellipse([(x-8)*k, 157*k, (x+8)*k, 173*k], fill=(58,160,230,255))
    # submarine (bottom half)
    d.polygon(P([(230,318),(320,318),(330,345),(220,345)]), fill=(255,207,51,255), outline=(6,42,74,255))
    d.polygon(P([(275,318),(275,285),(320,285),(320,296),(290,296),(290,318)]), fill=(255,207,51,255), outline=(6,42,74,255))
    d.rounded_rectangle([int(70*k), int(345*k), int(440*k), int(450*k)], radius=int(52*k), fill=(255,216,61,255), outline=(6,42,74,255), width=max(2,int(7*k)))
    d.polygon(P([(95,350),(65,325),(95,380)]), fill=(242,183,5,255))
    d.polygon(P([(95,445),(65,470),(95,415)]), fill=(242,183,5,255))
    for x in (150, 215, 280):
        d.ellipse([(x-20)*k, 378*k, (x+20)*k, 418*k], fill=(127,227,255,255), outline=(6,42,74,255), width=max(2,int(6*k)))
    d.ellipse([355*k, 372*k, 405*k, 424*k], fill=(191,243,255,255), outline=(6,42,74,255), width=max(2,int(6*k)))
    for (x, y, r) in ((470, 330, 9), (485, 440, 12), (40, 300, 8)):
        d.ellipse([(x-r)*k, (y-r)*k, (x+r)*k, (y+r)*k], outline=(255,255,255,220), width=max(1,int(4*k)))
    return im
for s in (192, 512):
    icon(s).save(f'icon-{s}.png')
