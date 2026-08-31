import os
from PIL import Image, ImageDraw, ImageFont

def generate_assets():
    os.makedirs("data/pages", exist_ok=True)
    os.makedirs("data/clippings", exist_ok=True)
    os.makedirs("data/pdfs", exist_ok=True)

    # Asset 1: Dainik Jagran (Hindi) Page 5
    img1 = Image.new('RGB', (800, 1100), color=(248, 246, 240)) # Warm paper color
    draw = ImageDraw.Draw(img1)
    
    # Header banner
    draw.rectangle([20, 20, 780, 80], fill=(180, 40, 40))
    draw.text((30, 30), "दैनिक जागरण - (Dainik Jagran)", fill=(255, 255, 255))
    draw.text((550, 35), "दिनांक: 27 अगस्त 2026 | पृष्ठ: 5", fill=(240, 240, 240))
    draw.line([(20, 90), (780, 90)], fill=(100, 100, 100), width=2)
    
    # Newspaper columns
    draw.rectangle([40, 120, 760, 380], outline=(200, 50, 50), width=2) # Article highlight box
    draw.text((50, 135), "विशेष समाचार: वित्तीय प्रौद्योगिकी (FinTech Alert)", fill=(180, 30, 30))
    draw.text((50, 170), "पेयू (PayU) भुगतान सेवा में बड़ी तकनीकी खामी, व्यापारियों के करोड़ों अटके", fill=(20, 20, 20))
    draw.text((50, 210), "नई दिल्ली (विशेष प्रतिनिधि):", fill=(50, 50, 50))
    draw.text((50, 240), "देश की प्रमुख डिजिटल भुगतान प्रदाता कंपनी पेयू (PayU) के सर्वर में मंगलवार", fill=(60, 60, 60))
    draw.text((50, 265), "रात आई बड़ी खराबी के कारण हजारों व्यापारियों के भुगतान अटक गए हैं।", fill=(60, 60, 60))
    draw.text((50, 290), "व्यापारी संगठनों ने भारतीय रिजर्व बैंक (RBI) से हस्तक्षेप की मांग की है।", fill=(60, 60, 60))
    draw.text((50, 315), "कंपनी के प्रवक्ता ने कहा कि तकनीकी टीम समस्या को सुलझा रही है।", fill=(60, 60, 60))
    draw.text((50, 340), "वित्त मंत्री निर्मला सीतारमण (Nirmala Sitharaman) ने मामले का संज्ञान लिया।", fill=(60, 60, 60))
    
    # Lower generic newspaper layout text
    draw.line([(40, 410), (760, 410)], fill=(150, 150, 150), width=1)
    draw.text((40, 430), "मौसम पूर्वानुमान: उत्तर भारत में भारी बारिश की चेतावनी...", fill=(100, 100, 100))
    draw.text((40, 470), "बाजार अपडेट: सेंसेक्स में 300 अंकों की गिरावट, निफ्टी 24,500 पर बंद...", fill=(100, 100, 100))
    draw.rectangle([40, 520, 380, 750], outline=(180, 180, 180), width=1)
    draw.text((50, 530), "स्थानीय समाचार - दिल्ली/एनसीआर", fill=(80, 80, 80))
    draw.rectangle([400, 520, 760, 750], outline=(180, 180, 180), width=1)
    draw.text((410, 530), "खेल जगत: भारत बनाम ऑस्ट्रेलिया सीरीज", fill=(80, 80, 80))
    
    img1.save("data/pages/dainik_jagran_p5.png")

    # Asset 2: Eenadu (Telugu) Page 8
    img2 = Image.new('RGB', (800, 1100), color=(250, 248, 242))
    draw2 = ImageDraw.Draw(img2)
    draw2.rectangle([20, 20, 780, 80], fill=(20, 100, 160))
    draw2.text((30, 30), "ఈనాడు - (Eenadu Telugu)", fill=(255, 255, 255))
    draw2.text((550, 35), "తేదీ: 27 ఆగస్టు 2026 | పేజీ: 8", fill=(240, 240, 240))
    
    draw2.rectangle([40, 120, 760, 380], outline=(200, 100, 30), width=2)
    draw2.text((50, 135), "వాణిజ్య వార్తలు (Business News)", fill=(160, 80, 20))
    draw2.text((50, 170), "పేయు (PayU) వ్యాలెట్ నిబంధనలపై ఆర్‌బీఐ (RBI) దర్యాప్తు సూచనలు", fill=(20, 20, 20))
    draw2.text((50, 210), "హైదరాబాద్ (బిజినెస్ డెస్క్):", fill=(50, 50, 50))
    draw2.text((50, 240), "డిజిటల్ పేమెంట్స్ సంస్థ పేయు (PayU) సేవలపై కస్టమర్ల నుంచి ఫిర్యాదులు వెల్లువెత్తుతున్నాయి.", fill=(60, 60, 60))
    draw2.text((50, 265), "నిబంధనల ఉల్లంఘన జరిగినట్లు ప్రాథమిక నివేదికలు స్పష్టం చేస్తున్నాయి.", fill=(60, 60, 60))
    draw2.text((50, 290), "మర్చంట్ గేట్‌వేలలో సాంకేతిక లోపాల వల్ల విక్రేతలు తీవ్ర నష్టపోయారు.", fill=(60, 60, 60))
    draw2.text((50, 315), "కేంద్ర ఆర్థిక శాఖ దీనిపై నివేదిక కోరింది.", fill=(60, 60, 60))

    img2.save("data/pages/eenadu_p8.png")

    # Asset 3: The Hindu (English) Page 3
    img3 = Image.new('RGB', (800, 1100), color=(255, 255, 255))
    draw3 = ImageDraw.Draw(img3)
    draw3.rectangle([20, 20, 780, 80], fill=(30, 40, 60))
    draw3.text((30, 30), "THE HINDU - National Edition", fill=(255, 255, 255))
    draw3.text((550, 35), "August 27, 2026 | Page 3", fill=(240, 240, 240))
    
    draw3.rectangle([40, 120, 760, 380], outline=(60, 100, 180), width=2)
    draw3.text((50, 135), "BUSINESS & ECONOMY", fill=(40, 80, 160))
    draw3.text((50, 170), "PayU announces expansion of merchant onboarding infrastructure in South Asia", fill=(20, 20, 20))
    draw3.text((50, 210), "Special Correspondent - CHENNAI:", fill=(50, 50, 50))
    draw3.text((50, 240), "Leading fintech service provider PayU today unveiled its new automated onboarding platform", fill=(60, 60, 60))
    draw3.text((50, 265), "aimed at small and medium enterprises across Tier-2 and Tier-3 Indian cities.", fill=(60, 60, 60))
    draw3.text((50, 290), "The company stated that transaction processing speeds will improve by 40 percent.", fill=(60, 60, 60))

    img3.save("data/pages/the_hindu_p3.png")

    # Asset 4: Bureau Email Clipping (Image Attachment)
    img4 = Image.new('RGB', (700, 850), color=(240, 235, 220))
    draw4 = ImageDraw.Draw(img4)
    draw4.rectangle([10, 10, 690, 840], outline=(120, 120, 120), width=3)
    draw4.rectangle([20, 20, 680, 70], fill=(160, 30, 30))
    draw4.text((30, 35), "[EMAIL ATTACHMENT - REGIONAL BUREAU CLIPPING]", fill=(255, 255, 255))
    
    draw4.text((40, 90), "Source: Tamil Newspaper Clipping (Dinakaran)", fill=(50, 50, 50))
    draw4.text((40, 120), "Date: 27-08-2026 | Bureau: Chennai Region", fill=(50, 50, 50))
    draw4.line([(30, 150), (670, 150)], fill=(180, 180, 180), width=2)
    
    draw4.text((40, 170), "தலைப்பு: பேயூ (PayU) கட்டண சேவையில் பாதுகாப்பு தணிக்கை எச்சரிக்கை", fill=(180, 20, 20))
    draw4.text((40, 210), "சென்னை:", fill=(30, 30, 30))
    draw4.text((40, 240), "பிரபல டிஜிட்டல் பணப்பரிவர்த்தனை நிறுவனமான PayU தளத்தில்", fill=(60, 60, 60))
    draw4.text((40, 270), "பாதுகாப்பு குறைபாடுகள் கண்டறியப்பட்டுள்ளதாக மத்திய சைபர் பிரிவு எச்சரித்துள்ளது.", fill=(60, 60, 60))
    draw4.text((40, 300), "வாடிக்கையாளர் தரவு பாதுகாப்பு குறித்து ஆர்பிஐ (RBI) விசாரணைக்கு உத்தரவிட்டுள்ளது.", fill=(60, 60, 60))
    draw4.text((40, 330), "நிறுவன அதிகாரிகள் உரிய விளக்கம் அளிக்க அவகாசம் வழங்கப்பட்டுள்ளது.", fill=(60, 60, 60))

    img4.save("data/clippings/payu_clipping.jpg")

    print("Sample image assets generated successfully!")

if __name__ == '__main__':
    generate_assets()
