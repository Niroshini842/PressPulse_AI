"""
Generate demo assets:
1. Tamil newspaper clipping (payu_clipping.jpg) — for email bureau workflow
2. Telugu newspaper page (eenadu_p8.png) — for Eenadu source
3. English newspaper page (the_hindu_p3.png) — for The Hindu source
"""
import os
from PIL import Image, ImageDraw, ImageFont
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PAGES_DIR = os.path.join(DATA_DIR, "pages")
CLIPS_DIR = os.path.join(DATA_DIR, "clippings")

os.makedirs(PAGES_DIR, exist_ok=True)
os.makedirs(CLIPS_DIR, exist_ok=True)

HINDI_REG  = os.path.join(DATA_DIR, "Hind-Regular.ttf")
HINDI_BOLD = os.path.join(DATA_DIR, "Hind-Bold.ttf")
TAMIL_REG  = os.path.join(DATA_DIR, "HindMadurai-Regular.ttf")
TAMIL_BOLD = os.path.join(DATA_DIR, "HindMadurai-Bold.ttf")
ARIAL      = "C:/Windows/Fonts/arial.ttf"
ARIAL_BOLD = "C:/Windows/Fonts/arialbd.ttf"

def lf(path, size):
    try: return ImageFont.truetype(path, size)
    except: return ImageFont.truetype(ARIAL, size)

def wrap_text(draw, text, x, y, max_w, font, fill, spacing=4):
    lines = []
    words = text.split()
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.getlength(test) <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bb = font.getbbox(line)
        y += (bb[3] - bb[1]) + spacing
    return y

# ─────────────────────────────────────────────────────────────────────────────
# 1. TAMIL NEWSPAPER CLIPPING: payu_clipping.jpg
# ─────────────────────────────────────────────────────────────────────────────
def gen_tamil_clipping():
    W, H = 900, 680
    BG = (248, 243, 228)
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    
    # Outer border  
    draw.rectangle([(3, 3), (W-4, H-4)], outline=(40, 30, 10), width=2)
    
    # Masthead
    draw.rectangle([(4, 4), (W-5, 72)], fill=(180, 25, 25))
    pub_name = "தினகரன்"
    f_mast = lf(TAMIL_BOLD, 44)
    pw = f_mast.getlength(pub_name)
    draw.text(((W - pw) / 2, 8), pub_name, font=f_mast, fill=(255, 248, 220))
    f_sub = lf(TAMIL_REG, 15)
    sub = "சென்னை பதிப்பு  •  27 ஆகஸ்ட் 2026  •  உண்மையோடு, உங்களுக்காக"
    sw = f_sub.getlength(sub)
    draw.text(((W - sw) / 2, 54), sub, font=f_sub, fill=(255, 220, 200))
    
    # Edition bar
    draw.rectangle([(4, 72), (W-5, 96)], fill=(215, 200, 165))
    f_cap = lf(TAMIL_REG, 13)
    draw.text((10, 77), "வியாபாரம் மற்றும் நிதி  •  FINTECH  •  BANKING", font=f_cap, fill=(50, 30, 10))
    draw.text((W - 180, 77), "பக்கம் 4", font=f_cap, fill=(50, 30, 10))
    
    # Headline
    f_hl = lf(TAMIL_BOLD, 26)
    f_body = lf(TAMIL_REG, 16)
    f_deck = lf(TAMIL_BOLD, 17)
    
    hl_y = 110
    hl = "பேயு (PayU) கட்டணச் சேவையில் தொழில்நுட்பக் கோளாறு; வணிகர்கள் கோபம்"
    hl_y = wrap_text(draw, hl, 14, hl_y, W - 28, f_hl, (20, 10, 5), spacing=4)
    
    draw.line([(14, hl_y + 5), (W - 14, hl_y + 5)], fill=(100, 60, 20), width=1)
    hl_y += 14
    
    deck = "ஆர்பிஐ மற்றும் நிர்மலா சீதாராமன் பேயு வாலட் ஒழுங்குமுறை விசாரணை உத்தரவிட்டனர்"
    hl_y = wrap_text(draw, deck, 14, hl_y, W - 28, f_deck, (120, 50, 10), spacing=3)
    hl_y += 8
    
    body = (
        "சென்னை. பேயு இந்தியா (PayU India) கட்டண சேவையில் ஆகஸ்ட் 26 நள்ளிரவு "
        "பெரும் தொழில்நுட்பக் கோளாறு ஏற்பட்டது. ஆயிரக்கணக்கான வணிகர்களின் "
        "கோடிக்கணக்கான ரூபாய் பரிவர்த்தனைகள் நிலுவையில் தங்கிவிட்டன.\n\n"
        "ஆர்பிஐ (RBI) பேயு நிறுவனத்திற்கு 48 மணி நேரத்திற்குள் அறிக்கை சமர்ப்பிக்க "
        "கட்டளையிட்டுள்ளது. மத்திய நிதி அமைச்சர் நிர்மலா சீதாராமன் நிலைமை குறித்து "
        "கவலை தெரிவித்துள்ளார். பேயு நிறுவனம் 72 மணி நேரத்திற்குள் அனைத்து "
        "நிலுவை கொடுப்பனவுகளும் வழங்கப்படும் என உறுதியளித்துள்ளது."
    )
    body_y = wrap_text(draw, body, 14, hl_y, W - 28, f_body, (35, 28, 20), spacing=5)
    
    # Clipping label
    draw.rectangle([(4, H - 34), (W-5, H-4)], fill=(215, 200, 165))
    draw.line([(4, H - 34), (W-5, H-34)], fill=(80, 50, 20), width=1)
    draw.text((10, H - 27), "தினகரன் | சென்னை பதிப்பு | 27.08.2026 | பக்கம் 4", font=f_cap, fill=(60, 40, 10))
    
    # Slight aging
    random.seed(99)
    pixels = img.load()
    for _ in range(1500):
        px, py = random.randint(0, W-1), random.randint(0, H-1)
        r, g, b = pixels[px, py]
        d = random.randint(-6, 6)
        pixels[px, py] = (max(0, min(255, r+d)), max(0, min(255, g+d)), max(0, min(255, b+d)))
    
    out = os.path.join(CLIPS_DIR, "payu_clipping.jpg")
    img.save(out, "JPEG", quality=88)
    print(f"Saved: {out} ({os.path.getsize(out)} bytes)")


# ─────────────────────────────────────────────────────────────────────────────
# 2. TELUGU PAGE: eenadu_p8.png  
# ─────────────────────────────────────────────────────────────────────────────
def gen_telugu_page():
    W, H = 1100, 1500
    img = Image.new("RGB", (W, H), (248, 242, 225))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(4, 4), (W-5, H-5)], outline=(40, 30, 10), width=2)
    
    # Masthead
    draw.rectangle([(5, 5), (W-6, 88)], fill=(18, 80, 40))
    f_m = lf(HINDI_BOLD, 48)
    t = "ఈనాడు"
    tw = f_m.getlength(t)
    draw.text(((W - tw) / 2, 12), t, font=f_m, fill=(255, 250, 200))
    f_s = lf(HINDI_REG, 15)
    s2 = "హైదరాబాద్ ఎడిషన్  •  27 ఆగస్ట్ 2026  •  పేజీ 8"
    s2w = f_s.getlength(s2)
    draw.text(((W - s2w) / 2, 62), s2, font=f_s, fill=(200, 240, 200))
    
    draw.rectangle([(5, 88), (W-6, 112)], fill=(200, 185, 150))
    draw.text((12, 93), "వ్యాపారం మరియు ఆర్థికం  •  FINTECH  •  BANKING  •  PAYMENTS", font=lf(HINDI_BOLD, 14), fill=(40, 25, 10))
    
    cy = 128
    f_hl = lf(HINDI_BOLD, 30)
    f_bdy = lf(HINDI_REG, 15)
    f_dk = lf(HINDI_BOLD, 17)
    
    hl = "పేయు వాలెట్ నిబంధనలపై ఆర్‌బీఐ దర్యాప్తు సూచనలు"
    cy = wrap_text(draw, hl, 14, cy, W - 28, f_hl, (20, 10, 5), spacing=5)
    draw.line([(14, cy + 4), (W-14, cy + 4)], fill=(80, 60, 20), width=1)
    cy += 14
    dk = "నిర్మలా సీతారామన్ పేయు (PayU) చెల్లింపు వ్యవస్థపై ఆర్‌బీఐకి నివేదిక కోరారు"
    cy = wrap_text(draw, dk, 14, cy, W - 28, f_dk, (100, 50, 10), spacing=4)
    cy += 10
    body = ("హైదరాబాద్. పేయు ఇండియా (PayU India) చెల్లింపు సేవలో సాంకేతిక లోపం "
            "ఆగస్ట్ 26 అర్థరాత్రి ఏర్పడింది. వేలాది వ్యాపారుల కోట్ల రూపాయల లావాదేవీలు "
            "నిలిపివేయబడ్డాయి. ఆర్‌బీఐ (RBI) 48 గంటల్లో నివేదిక సమర్పించాలని ఆదేశించింది.\n\n"
            "కేంద్ర ఆర్థిక మంత్రి నిర్మలా సీతారామన్ పేయు ఉన్నత యాజమాన్యం నుండి నివేదిక "
            "తీసుకున్నారు. పేయు 72 గంటల్లో అన్ని పెండింగ్ చెల్లింపులు జారీ చేస్తామని "
            "హామీ ఇచ్చింది.")
    wrap_text(draw, body, 14, cy, W - 28, f_bdy, (35, 28, 20), spacing=5)
    
    # Page number
    pn_y = H - 35
    draw.line([(14, pn_y), (W-14, pn_y)], fill=(80, 60, 20), width=1)
    draw.text((14, pn_y + 8), "పేజీ 8", font=lf(HINDI_BOLD, 16), fill=(60, 40, 10))
    rw = lf(HINDI_REG, 13).getlength("ఈనాడు, హైదరాబాద్ — 27 ఆగస్ట్ 2026")
    draw.text((W - rw - 14, pn_y + 8), "ఈనాడు, హైదరాబాద్ — 27 ఆగస్ట్ 2026", font=lf(HINDI_REG, 13), fill=(60, 40, 10))
    
    out = os.path.join(PAGES_DIR, "eenadu_p8.png")
    img.save(out, "PNG")
    print(f"Saved: {out} ({os.path.getsize(out)} bytes)")


# ─────────────────────────────────────────────────────────────────────────────
# 3. ENGLISH PAGE: the_hindu_p3.png
# ─────────────────────────────────────────────────────────────────────────────
def gen_english_page():
    W, H = 1100, 1500
    img = Image.new("RGB", (W, H), (250, 245, 232))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(4, 4), (W-5, H-5)], outline=(30, 20, 5), width=2)
    
    draw.rectangle([(5, 5), (W-6, 90)], fill=(20, 25, 80))
    f_m = lf(ARIAL_BOLD, 52)
    t = "THE HINDU"
    tw = f_m.getlength(t)
    draw.text(((W - tw)/2, 10), t, font=f_m, fill=(255, 252, 230))
    f_s = lf(ARIAL, 14)
    s2 = "Chennai Edition  •  Wednesday, August 27, 2026  •  Page 3"
    s2w = f_s.getlength(s2)
    draw.text(((W - s2w)/2, 64), s2, font=f_s, fill=(200, 210, 240))
    
    draw.rectangle([(5, 90), (W-6, 114)], fill=(200, 185, 150))
    draw.text((12, 96), "BUSINESS  |  FINTECH  |  BANKING  |  PAYMENTS", font=lf(ARIAL_BOLD, 13), fill=(30, 20, 5))
    
    cy = 130
    f_hl = lf(ARIAL_BOLD, 28)
    f_dk = lf(ARIAL_BOLD, 16)
    f_bdy = lf(ARIAL, 15)
    
    hl = "PayU announces expansion of merchant onboarding infrastructure in South Asia"
    cy = wrap_text(draw, hl, 14, cy, W - 28, f_hl, (15, 10, 5), spacing=4)
    draw.line([(14, cy + 5), (W - 14, cy + 5)], fill=(60, 45, 20), width=1)
    cy += 14
    dk = "RBI and Finance Minister Nirmala Sitharaman seek urgent status report on PayU technical disruption"
    cy = wrap_text(draw, dk, 14, cy, W - 28, f_dk, (90, 55, 15), spacing=3)
    cy += 10
    body = ("Chennai / New Delhi. PayU India, one of the leading payment gateway operators in South Asia, "
            "is facing scrutiny from the Reserve Bank of India (RBI) after a major technical disruption "
            "to its payment processing services affected over three lakh merchants across India.\n\n"
            "Finance Minister Nirmala Sitharaman, in a statement, said the government has taken note "
            "of the situation and that RBI would ensure merchants' pending settlements are cleared on priority. "
            "PayU has committed to resolving the issue within 72 hours and restoring full service.\n\n"
            "The incident comes at a sensitive time as PayU's payment aggregator licence renewal is pending "
            "with the RBI. Analysts said the disruption could delay the renewal process.")
    wrap_text(draw, body, 14, cy, W - 28, f_bdy, (30, 24, 15), spacing=5)
    
    pn_y = H - 35
    draw.line([(14, pn_y), (W-14, pn_y)], fill=(60, 40, 20), width=1)
    draw.text((14, pn_y + 8), "Page 3", font=lf(ARIAL_BOLD, 15), fill=(50, 35, 10))
    rt = "The Hindu, Chennai — August 27, 2026"
    rw = lf(ARIAL, 13).getlength(rt)
    draw.text((W - rw - 14, pn_y + 8), rt, font=lf(ARIAL, 13), fill=(50, 35, 10))
    
    out = os.path.join(PAGES_DIR, "the_hindu_p3.png")
    img.save(out, "PNG")
    print(f"Saved: {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    print("Generating all demo visual assets...")
    gen_tamil_clipping()
    gen_telugu_page()
    gen_english_page()
    
    # Mirror to top-level /data dir too (both paths must work)
    import shutil
    alt_base = "c:/Users/Niroshini/FashionAi/data"
    os.makedirs(f"{alt_base}/pages", exist_ok=True)
    os.makedirs(f"{alt_base}/clippings", exist_ok=True)
    for f in ["eenadu_p8.png", "the_hindu_p3.png", "dainik_jagran_p5.png"]:
        src = os.path.join(PAGES_DIR, f)
        if os.path.exists(src):
            shutil.copy2(src, f"{alt_base}/pages/{f}")
    shutil.copy2(os.path.join(CLIPS_DIR, "payu_clipping.jpg"), f"{alt_base}/clippings/payu_clipping.jpg")
    print("All demo assets generated and mirrored successfully!")
