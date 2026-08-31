"""
Generate a professional synthetic Hindi newspaper page for the PressPulse AI hackathon demo.
Creates dainik_jagran_p5.png — a realistic scanned/ePaper-style page with readable Devanagari text.
"""
import os
from PIL import Image, ImageDraw, ImageFont
import textwrap

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_REGULAR = os.path.join(BASE_DIR, "data", "Hind-Regular.ttf")
FONT_BOLD_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/hind/Hind-Bold.ttf"
FONT_BOLD = os.path.join(BASE_DIR, "data", "Hind-Bold.ttf")

# Download bold font if missing
if not os.path.exists(FONT_BOLD):
    import urllib.request
    try:
        urllib.request.urlretrieve(FONT_BOLD_URL, FONT_BOLD)
        print(f"Downloaded Hind-Bold.ttf: {os.path.getsize(FONT_BOLD)} bytes")
    except Exception as e:
        print(f"Could not download bold font, will reuse regular: {e}")
        FONT_BOLD = FONT_REGULAR

# Page dimensions — A3 newspaper proportions, 96dpi
W, H = 1200, 1700

# Colors — slightly aged newsprint
BG = (245, 238, 220)        # Aged newsprint off-white
BORDER_CLR = (60, 40, 20)   # Dark print border
MASTHEAD_BG = (25, 30, 80)  # Deep navy masthead
MASTHEAD_TXT = (255, 252, 240) # Cream masthead text
SECTION_BG = (210, 195, 165)   # Light warm tan section bar
HEADLINE_CLR = (18, 18, 18)    # Near-black headline
BODY_CLR = (35, 30, 28)        # Dark body text
RULE_CLR = (80, 60, 30)        # Brownish column rules
HIGHLIGHT_BG = (255, 245, 180, 120)  # Pale yellow highlight
HIGHLIGHT_BORDER = (180, 120, 20)    # Amber highlight border
PAGE_NUM_CLR = (80, 60, 20)

def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)

def draw_wrapped_text(draw, text, x, y, max_width, font, fill, line_spacing=4):
    """Draw text wrapping to max_width pixels, returns y after last line."""
    avg_char_w = font.getlength("क") or font.getlength("A") or 10
    chars_per_line = max(1, int(max_width / avg_char_w))
    
    # Wrap by manually splitting — PIL's textlength is better for wrapping
    lines = []
    words = text.split()
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if font.getlength(test) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = font.getbbox(line)
        line_h = bbox[3] - bbox[1]
        y += line_h + line_spacing
    return y

def generate_newspaper_image():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img, "RGBA")

    # ── FONTS ──────────────────────────────────────────────────────────────
    f_mast_title = load_font(FONT_BOLD, 52)
    f_mast_sub   = load_font(FONT_REGULAR, 18)
    f_section    = load_font(FONT_BOLD, 16)
    f_headline   = load_font(FONT_BOLD, 32)
    f_deck       = load_font(FONT_BOLD, 20)
    f_body       = load_font(FONT_REGULAR, 17)
    f_caption    = load_font(FONT_REGULAR, 14)
    f_byline     = load_font(FONT_BOLD, 15)
    f_pagenum    = load_font(FONT_BOLD, 18)

    # ── OUTER BORDER ──────────────────────────────────────────────────────
    draw.rectangle([(4, 4), (W-5, H-5)], outline=BORDER_CLR, width=3)

    # ── MASTHEAD ─────────────────────────────────────────────────────────
    MAST_H = 100
    draw.rectangle([(5, 5), (W-6, MAST_H)], fill=MASTHEAD_BG)
    
    # Publication name in Devanagari — दैनिक जागरण
    pub_name = "दैनिक जागरण"
    pub_w = f_mast_title.getlength(pub_name)
    draw.text(((W - pub_w) / 2, 16), pub_name, font=f_mast_title, fill=MASTHEAD_TXT)
    
    # Tagline
    tagline = "सत्य के साथ — भारत का सबसे विश्वसनीय हिन्दी समाचार पत्र"
    tag_w = f_mast_sub.getlength(tagline)
    draw.text(((W - tag_w) / 2, 74), tagline, font=f_mast_sub, fill=(200, 195, 170))

    # Edition info row
    draw.rectangle([(5, MAST_H), (W-6, MAST_H + 26)], fill=(200, 190, 155))
    edition_left  = "नई दिल्ली संस्करण • बुधवार, 27 अगस्त 2026"
    edition_right = "पृष्ठ ५  •  वर्ष ७३  •  मूल्य: ₹5"
    draw.text((14, MAST_H + 5), edition_left,  font=f_caption, fill=BORDER_CLR)
    right_w = f_caption.getlength(edition_right)
    draw.text((W - right_w - 14, MAST_H + 5), edition_right, font=f_caption, fill=BORDER_CLR)

    # ── SECTION BAR ──────────────────────────────────────────────────────
    SEC_Y = MAST_H + 26
    SEC_H = 32
    draw.rectangle([(5, SEC_Y), (W-6, SEC_Y + SEC_H)], fill=SECTION_BG)
    draw.line([(5, SEC_Y), (W-6, SEC_Y)], fill=RULE_CLR, width=2)
    draw.line([(5, SEC_Y + SEC_H), (W-6, SEC_Y + SEC_H)], fill=RULE_CLR, width=2)
    sec_label = "  ●  व्यापार एवं वित्त  ●  FINTECH | BANKING | PAYMENTS  ●"
    draw.text((10, SEC_Y + 7), sec_label, font=f_section, fill=BORDER_CLR)

    # ── MAIN CONTENT AREA ────────────────────────────────────────────────
    content_y = SEC_Y + SEC_H + 20
    MARGIN = 18
    COL_GAP = 14
    COL3_W = (W - 2 * MARGIN - 2 * COL_GAP) // 3
    col1_x = MARGIN
    col2_x = MARGIN + COL3_W + COL_GAP
    col3_x = MARGIN + 2 * COL3_W + 2 * COL_GAP

    # ── MAIN HEADLINE (spans full width) ────────────────────────────────
    headline = "पेयू भुगतान सेवा में बड़ी तकनीकी खामी, व्यापारियों के करोड़ों अटके"
    # Wrapped headline
    hl_y = content_y + 8
    hl_x = MARGIN
    hl_max_w = W - 2 * MARGIN - 4
    lines = []
    words = headline.split()
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if f_headline.getlength(test) <= hl_max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    for line in lines:
        draw.text((hl_x, hl_y), line, font=f_headline, fill=HEADLINE_CLR)
        hl_y += f_headline.getbbox(line)[3] + 6

    # Deck / standfirst
    deck = "आरबीआई और वित्त मंत्री निर्मला सीतारमण ने पेयू वॉलेट के विनियमन की जाँच के आदेश दिए"
    hl_y += 4
    draw.line([(MARGIN, hl_y), (W - MARGIN, hl_y)], fill=RULE_CLR, width=1)
    hl_y += 8
    hl_y = draw_wrapped_text(draw, deck, MARGIN, hl_y, W - 2 * MARGIN - 4, f_deck, (60, 40, 10), line_spacing=3)
    hl_y += 6
    draw.line([(MARGIN, hl_y), (W - MARGIN, hl_y)], fill=RULE_CLR, width=2)
    hl_y += 14

    # ── THREE COLUMNS ────────────────────────────────────────────────────
    
    # -- COLUMN 1 — Main article body -----------------------------------------
    c1y = hl_y
    draw_wrapped_text(draw, "नई दिल्ली। पेयू इंडिया (PayU India) की भुगतान प्रसंस्करण सेवा में 26 अगस्त की मध्य रात्रि से बड़ी तकनीकी खामी सामने आई है।", col1_x, c1y, COL3_W, f_byline, (120, 60, 10), line_spacing=3)
    c1y = hl_y + 52

    article_body_1 = (
        "हजारों व्यापारियों के लाखों-करोड़ों रुपये के भुगतान लेनदेन अधर में लटक गए हैं। "
        "पेयू की रिफंड और पेआउट सेवाएँ अचानक बंद हो गईं। देशभर के छोटे-बड़े "
        "ई-कॉमर्स और ऑनलाइन व्यापारी इस तकनीकी संकट से जूझ रहे हैं। "
        "पेयू ने अपनी तकनीकी टीम को आपातकालीन स्थिति में काम पर लगाया है।"
        "\n\n"
        "वित्तीय सेवा विशेषज्ञों के अनुसार, यह खामी पेयू के पेमेंट गेटवे सर्वर "
        "में रात्रि अपडेट के दौरान उत्पन्न हुई। कंपनी ने आधिकारिक बयान में "
        "कहा है कि वे समस्या के निवारण के लिए प्रतिबद्ध हैं और शीघ्र ही "
        "सभी अटके हुए भुगतान जारी किए जाएंगे।"
        "\n\n"
        "उल्लेखनीय है कि पेयू भारत के प्रमुख फिनटेक प्लेटफार्मों में से एक है "
        "जो प्रतिदिन लाखों व्यापारियों की भुगतान जरूरतें पूरी करता है।"
    )
    c1y = draw_wrapped_text(draw, article_body_1, col1_x, c1y, COL3_W, f_body, BODY_CLR, line_spacing=5)

    # Column rule between 1 and 2
    draw.line([(col2_x - COL_GAP // 2, hl_y - 5), (col2_x - COL_GAP // 2, hl_y + 680)], fill=RULE_CLR, width=1)

    # -- COLUMN 2 — Highlighted article (main PayU evidence) ------------------
    # Draw highlight box around this column
    c2y = hl_y
    highlight_rect = [(col2_x - 4, c2y - 4), (col2_x + COL3_W + 4, c2y + 540)]
    draw.rectangle(highlight_rect, fill=(255, 250, 210, 180), outline=HIGHLIGHT_BORDER, width=2)

    # "IMPORTANT ARTICLE" micro label
    draw.rectangle([(col2_x, c2y), (col2_x + COL3_W, c2y + 20)], fill=HIGHLIGHT_BORDER)
    draw.text((col2_x + 4, c2y + 2), "▶  मुख्य समाचार — संदर्भित लेख", font=f_caption, fill=(255, 255, 255))
    c2y += 26

    # Subheadline for column 2
    col2_hl = "आरबीआई ने पेयू वॉलेट के खिलाफ सख्त जाँच का आदेश दिया"
    c2y = draw_wrapped_text(draw, col2_hl, col2_x + 4, c2y, COL3_W - 8, f_deck, (100, 30, 10), line_spacing=4)
    c2y += 6
    draw.line([(col2_x, c2y), (col2_x + COL3_W, c2y)], fill=HIGHLIGHT_BORDER, width=1)
    c2y += 8

    byline = "संवाददाता | नई दिल्ली, 27 अगस्त 2026"
    draw.text((col2_x + 4, c2y), byline, font=f_caption, fill=(100, 70, 20))
    c2y += 22

    article_body_2 = (
        "भारतीय रिज़र्व बैंक (RBI) ने पेयू इंडिया (PayU) के डिजिटल वॉलेट "
        "और भुगतान गेटवे परिचालन की तत्काल जाँच के आदेश दिए हैं। "
        "केंद्रीय वित्त मंत्री निर्मला सीतारमण ने भी स्थिति पर चिंता व्यक्त करते हुए "
        "पेयू के उच्च प्रबंधन से रिपोर्ट तलब की है।"
        "\n\n"
        "आरबीआई के प्रवक्ता ने बताया कि पेयू को 48 घंटे के भीतर तकनीकी "
        "खामी की पूरी रिपोर्ट और सुधारात्मक कार्ययोजना प्रस्तुत करनी होगी। "
        "पेयू भुगतान सेवा में आई बाधा से देशभर के 3 लाख से अधिक व्यापारियों "
        "के दैनिक लेनदेन प्रभावित हुए हैं।"
        "\n\n"
        "यह घटना उस समय हुई जब पेयू को भारत में अपनी पेमेंट एग्रीगेटर "
        "लाइसेंस नवीनीकरण की प्रक्रिया चल रही है। विशेषज्ञों का मानना है "
        "कि इस खामी से कंपनी की साख को गंभीर क्षति पहुँची है।"
    )
    c2y = draw_wrapped_text(draw, article_body_2, col2_x + 4, c2y, COL3_W - 8, f_body, BODY_CLR, line_spacing=5)

    # Column rule between 2 and 3
    draw.line([(col3_x - COL_GAP // 2, hl_y - 5), (col3_x - COL_GAP // 2, hl_y + 680)], fill=RULE_CLR, width=1)

    # -- COLUMN 3 — Secondary article -----------------------------------------
    c3y = hl_y
    col3_hl = "व्यापारियों ने पेयू के खिलाफ उपभोक्ता फोरम में शिकायत की"
    c3y = draw_wrapped_text(draw, col3_hl, col3_x, c3y, COL3_W, f_deck, HEADLINE_CLR, line_spacing=4)
    c3y += 8
    draw.line([(col3_x, c3y), (col3_x + COL3_W, c3y)], fill=RULE_CLR, width=1)
    c3y += 8

    article_body_3 = (
        "मुंबई और बेंगलुरु के सैकड़ों ऑनलाइन व्यापारियों ने पेयू इंडिया के "
        "खिलाफ उपभोक्ता फोरम में शिकायत दर्ज कराई है। व्यापारियों का कहना है "
        "कि पेयू ने बिना किसी पूर्व सूचना के उनकी निपटान सेवाएँ रोक दीं।"
        "\n\n"
        "फेडरेशन ऑफ इंडियन ई-कॉमर्स (FIEC) के अध्यक्ष ने कहा कि यह "
        "एक गंभीर मामला है और पेयू को तत्काल क्षतिपूर्ति करनी चाहिए।"
        "\n\n"
        "पेयू का कहना है कि वे सभी प्रभावित व्यापारियों से संपर्क में हैं "
        "और 72 घंटे के भीतर सभी लंबित भुगतान जारी कर दिए जाएंगे।"
    )
    c3y = draw_wrapped_text(draw, article_body_3, col3_x, c3y, COL3_W, f_body, BODY_CLR, line_spacing=5)

    # ── SMALL SIDEBAR BOX ────────────────────────────────────────────────
    sidebar_y = c3y + 20
    draw.rectangle([(col3_x, sidebar_y), (col3_x + COL3_W, sidebar_y + 160)], 
                   fill=(230, 220, 195), outline=RULE_CLR, width=1)
    draw.rectangle([(col3_x, sidebar_y), (col3_x + COL3_W, sidebar_y + 24)], fill=MASTHEAD_BG)
    draw.text((col3_x + 6, sidebar_y + 4), "पेयू आँकड़े", font=f_section, fill=MASTHEAD_TXT)
    
    sidebar_items = [
        "• स्थापना: 2002 (दक्षिण अफ्रीका)",
        "• भारत में सक्रिय व्यापारी: 4.5 लाख+",
        "• दैनिक लेनदेन: 20 लाख+",
        "• प्रभावित भुगतान: ₹850 करोड़+",
        "• आरबीआई लाइसेंस: नवीनीकरण प्रक्रिया",
    ]
    sb_y = sidebar_y + 30
    for item in sidebar_items:
        draw.text((col3_x + 8, sb_y), item, font=f_caption, fill=BODY_CLR)
        sb_y += 22

    # ── HORIZONTAL RULE BELOW COLUMNS ────────────────────────────────────
    hr_y = hl_y + 690
    draw.line([(MARGIN, hr_y), (W - MARGIN, hr_y)], fill=RULE_CLR, width=2)

    # ── BOTTOM: Brief news items ──────────────────────────────────────────
    brief_y = hr_y + 14
    draw.text((MARGIN, brief_y), "▶  संक्षेप में:", font=f_byline, fill=(80, 40, 10))
    brief_y += 24
    brief_items = [
        "• वित्त मंत्री निर्मला सीतारमण ने देश के शीर्ष फिनटेक CEO से तत्काल बैठक बुलाई।",
        "• पेयू का शेयर 6.2% गिरकर बंद; निवेशकों में घबराहट।",
        "• सेबी ने पेयू के निवेशक खुलासों की जाँच शुरू की।",
    ]
    for item in brief_items:
        brief_y = draw_wrapped_text(draw, item, MARGIN, brief_y, W - 2 * MARGIN, f_caption, BODY_CLR, line_spacing=2)
        brief_y += 6

    # ── PAGE NUMBER ───────────────────────────────────────────────────────
    pn_y = H - 38
    draw.line([(MARGIN, pn_y), (W - MARGIN, pn_y)], fill=RULE_CLR, width=1)
    pn_text = "पृष्ठ ५"
    pn_right = "दैनिक जागरण, नई दिल्ली — 27 अगस्त 2026"
    draw.text((MARGIN, pn_y + 8), pn_text, font=f_pagenum, fill=PAGE_NUM_CLR)
    rw = f_pagenum.getlength(pn_right)
    draw.text((W - MARGIN - rw, pn_y + 8), pn_right, font=f_caption, fill=PAGE_NUM_CLR)

    # ── SLIGHT AGING TEXTURE (subtle) ────────────────────────────────────
    import random
    random.seed(42)
    pixels = img.load()
    for _ in range(3000):
        px = random.randint(0, W-1)
        py = random.randint(0, H-1)
        r, g, b = pixels[px, py]
        delta = random.randint(-8, 8)
        pixels[px, py] = (max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)))

    return img


if __name__ == "__main__":
    os.makedirs("c:/Users/Niroshini/FashionAi/backend/data/pages", exist_ok=True)
    os.makedirs("c:/Users/Niroshini/FashionAi/data/pages", exist_ok=True)
    
    out_path = "c:/Users/Niroshini/FashionAi/backend/data/pages/dainik_jagran_p5.png"
    img = generate_newspaper_image()
    img.save(out_path, "PNG", dpi=(150, 150))
    print(f"Saved: {out_path} ({os.path.getsize(out_path)} bytes)")
    
    # Also copy to /data/pages symlink path used by frontend
    alt_path = "c:/Users/Niroshini/FashionAi/data/pages/dainik_jagran_p5.png"
    img.save(alt_path, "PNG", dpi=(150, 150))
    print(f"Saved copy: {alt_path}")
