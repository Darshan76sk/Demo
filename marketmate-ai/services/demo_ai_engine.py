import re


def _format_price(val):
    try:
        num = float(val or 0)
        return str(int(num)) if num.is_integer() else f"{num:.2f}"
    except Exception:
        return "0"


def _compute_discounted_price(price, offer_text):
    price = float(price or 0)
    if not offer_text or price <= 0:
        return price, ""
    pct_match = re.search(r"(\d+(?:\.\d+)?)\s*%", offer_text)
    if pct_match:
        pct = float(pct_match.group(1))
        final_p = max(0, round(price * (1 - pct / 100)))
        return final_p, f"{int(pct) if pct.is_integer() else pct}% off"
    amt_match = re.search(r"(?:₹|rs\.?\s*)(\d+(?:\.\d+)?)", offer_text, re.I)
    if amt_match:
        amt = float(amt_match.group(1))
        final_p = max(0, round(price - amt))
        return final_p, f"₹{int(amt)} off"
    return price, offer_text.strip()


def demo_social_content(business, params):
    shop = business["business_name"]
    loc = business["location"]
    phone = business.get("contact_phone") or "our shop"
    prod = params["product_name"]
    orig_price = float(params.get("product_price") or 0)
    offer = (params.get("offer_text") or "").strip()
    desc = (params.get("product_description") or "").strip()
    lang = params.get("language", "English")

    final_price, clean_offer = _compute_discounted_price(orig_price, offer)
    orig_str = _format_price(orig_price)
    final_str = _format_price(final_price)
    shop_tag = re.sub(r"[^A-Za-z0-9]", "", shop) or "LocalShop"
    prod_tag = re.sub(r"[^A-Za-z0-9]", "", prod) or "Special"
    city_tag = re.sub(r"[^A-Za-z0-9]", "", loc.split(",")[0]) or "Local"

    has_price_drop = orig_price > 0 and final_price < orig_price

    if lang == "Kannada":
        price_line = (
            f"₹{orig_str} ಬೆಲೆಯ {prod} ಈಗ ಕೇವಲ ₹{final_str} ({clean_offer})!"
            if has_price_drop
            else (f"ಕೇವಲ ₹{orig_str} ಬೆಲೆಯಲ್ಲಿ {prod}!" if orig_price > 0 else f"ನಮ್ಮ ವಿಶೇಷ {prod}!")
        )
        return {
            "headline": f"{shop} ವಿಶೇಷ: {prod} ಆಫರ್!",
            "whatsapp_message": f"ನಮಸ್ಕಾರ! {shop} ({loc}) ನಿಂದ ಶುಭ ಸುದ್ದಿ. {price_line} {desc} ಇಂದೇ ಆರ್ಡರ್ ಮಾಡಲು {phone} ಗೆ ಕರೆ ಅಥವಾ ಮೆಸೇಜ್ ಮಾಡಿ!",
            "instagram_caption": f"ನಿಮ್ಮ ದಿನವನ್ನು ಇನ್ನಷ್ಟು ವಿಶೇಷವಾಗಿಸಿ! {shop} ನಲ್ಲಿ {price_line} ತಾಜಾ ಗುಣಮಟ್ಟ ಮತ್ತು ನಿಮ್ಮ ನೆಚ್ಚಿನ ರುಚಿ. ಸ್ಥಳ: {loc}.",
            "facebook_ad": f"{loc} ಸುತ್ತಮುತ್ತಲಿನ ಗ್ರಾಹಕರಿಗಾಗಿ {shop} ತಂದಿದೆ {prod}! {price_line} {desc} ಇಂದೇ ಭೇಟಿ ನೀಡಿ ಅಥವಾ {phone} ಗೆ ಸಂಪರ್ಕಿಸಿ.",
            "product_description": f"{shop} ನಲ್ಲಿ ತಾಜಾವಾಗಿ ತಯಾರಿಸಿದ {prod}. {desc or 'ಉತ್ತಮ ಗುಣಮಟ್ಟ ಮತ್ತು ಕೈಗೆಟುಕುವ ಬೆಲೆ.'}",
            "hashtags": f"#{shop_tag} #{prod_tag} #{city_tag}Local #SupportLocal",
        }

    if lang == "Hindi":
        price_line = (
            f"₹{orig_str} वाला {prod} अब सिर्फ ₹{final_str} में ({clean_offer})!"
            if has_price_drop
            else (f"सिर्फ ₹{orig_str} में शानदार {prod}!" if orig_price > 0 else f"हमारा खास {prod}!")
        )
        return {
            "headline": f"{shop} स्पेशल: {prod} पर शानदार ऑफर!",
            "whatsapp_message": f"नमस्ते! {shop} ({loc}) की तरफ से खास ऑफर। {price_line} {desc} आज ही ऑर्डर करने के लिए {phone} पर मैसेज या कॉल करें!",
            "instagram_caption": f"हर पल को बनाएं खास! {shop} पर पाएं {price_line} ताज़ा क्वालिटी और बेहतरीन स्वाद। पता: {loc}।",
            "facebook_ad": f"{loc} के हमारे सभी ग्राहकों के लिए {shop} लाया है {prod}! {price_line} {desc} आज ही दुकान पर आएं या {phone} पर संपर्क करें।",
            "product_description": f"{shop} का ताज़ा और भरोसेमंद {prod}। {desc or 'बेहतरीन क्वालिटी और सही दाम।'}",
            "hashtags": f"#{shop_tag} #{prod_tag} #{city_tag}Shop #VocalForLocal",
        }

    # English default
    if has_price_drop:
        price_phrase = f"at just ₹{final_str} (instead of ₹{orig_str} — {clean_offer})"
    elif orig_price > 0:
        price_phrase = f"at just ₹{orig_str}"
    else:
        price_phrase = "made fresh for you"

    offer_note = f" Special offer: {offer}." if offer and not has_price_drop else ""
    extra = f" {desc}" if desc else ""

    return {
        "headline": f"Fresh from {shop}: {prod} {price_phrase.capitalize()}!",
        "whatsapp_message": (
            f"Hello! Make your day brighter with {prod} from {shop} ({loc}) {price_phrase}!{offer_note}{extra} "
            f"Order today or call/WhatsApp us at {phone}."
        ),
        "instagram_caption": (
            f"Your local favorite is waiting at {shop}! Grab our {prod} {price_phrase}.{extra} "
            f"Visit us in {loc} or DM us to reserve yours today!"
        ),
        "facebook_ad": (
            f"Neighbors in {loc} — treat yourself to {prod} from {shop}, available {price_phrase}!{offer_note}{extra} "
            f"Drop by our shop or reach us on {phone} to order."
        ),
        "product_description": (
            f"Handpicked quality from {shop} in {loc}: {prod}.{extra or ' Fresh, reliable, and loved by local families.'}"
        ),
        "hashtags": f"#{shop_tag} #{prod_tag} #{city_tag}Local #SupportLocal #ShopSmall",
    }


def demo_marketing_ideas(business, params):
    shop = business["business_name"]
    loc = business["location"]
    goal = params.get("goal", "Get more customers")
    prod = params.get("product_name") or "your best-selling items"
    lang = params.get("language", "English")

    if lang == "Kannada":
        return [
            {
                "title": "ವಾಟ್ಸಾಪ್ ಸ್ಟೇಟಸ್ ಮೂಲಕ ಪ್ರತಿದಿನ ಹಂಚಿಕೊಳ್ಳಿ",
                "how_to_do_it": f"ಪ್ರತಿದಿನ ಬೆಳಿಗ್ಗೆ {prod} ನ ಸ್ಪಷ್ಟ ಫೋಟೋ ತೆಗೆದು ನಿಮ್ಮ ವಾಟ್ಸಾಪ್ ಸ್ಟೇಟಸ್‌ನಲ್ಲಿ ಹಾಕಿ. ಬೆಲೆ ಮತ್ತು {shop} ಸ್ಥಳವನ್ನು ಬರೆಯಿರಿ.",
                "where_to_share": "WhatsApp Status & Local Groups",
                "why_it_works": "ನಿಮ್ಮ ಫೋನ್‌ನಲ್ಲಿರುವ ನಿಯಮಿತ ಗ್ರಾಹಕರು ಪ್ರತಿದಿನ ನೋಡಿ ತಕ್ಷಣ ಆರ್ಡರ್ ಮಾಡುತ್ತಾರೆ.",
            },
            {
                "title": "ಶುಕ್ರವಾರ-ಭಾನುವಾರದ ವಿಶೇಷ ಆಫರ್ ನೀಡಿ",
                "how_to_do_it": f"{goal} ಸಾಧಿಸಲು ವಾರಾಂತ್ಯದಲ್ಲಿ {prod} ಮೇಲೆ ಸಣ್ಣ ಕಾಂಬೋ ಅಥವಾ 10% ರಿಯಾಯಿತಿ ನೀಡಿ ಅಂಗಡಿ ಬೋರ್ಡ್‌ನಲ್ಲಿ ಬರೆಯಿರಿ.",
                "where_to_share": "Shop Counter & WhatsApp",
                "why_it_works": "ವಾರಾಂತ್ಯದಲ್ಲಿ ಕುಟುಂಬಗಳು ಹೆಚ್ಚಾಗಿ ಖರೀದಿಸುವುದರಿಂದ ಜನಸಂದಣಿ ಹೆಚ್ಚಾಗುತ್ತದೆ.",
            },
            {
                "title": "ಸ್ನೇಹಿತರನ್ನು ಕರೆತಂದರೆ ಸಣ್ಣ ಉಡುಗೊರೆ",
                "how_to_do_it": "ಹಳೆಯ ಗ್ರಾಹಕರು ಹೊಸ ಸ್ನೇಹಿತರನ್ನು ಕರೆತಂದರೆ ಇಬ್ಬರಿಗೂ ಸಣ್ಣ ಡಿಸ್ಕೌಂಟ್ ಅಥವಾ ಉಚಿತ ಸ್ಯಾಂಪಲ್ ನೀಡಿ.",
                "where_to_share": "In-Shop Word of Mouth",
                "why_it_works": "ಸ್ಥಳೀಯರಲ್ಲಿ ನಂಬಿಕೆ ಬೇಗ ಬೆಳೆಯುತ್ತದೆ ಮತ್ತು ಜಾಹೀರಾತು ವೆಚ್ಚ ಇರುವುದಿಲ್ಲ.",
            },
            {
                "title": "ಗೂಗಲ್ ಮ್ಯಾಪ್ಸ್ ಮತ್ತು ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್ ಫೋಟೋಗಳು",
                "how_to_do_it": f"{loc} ನಲ್ಲಿ ಹೊಸ ಗ್ರಾಹಕರು ಹುಡುಕಿದಾಗ ಸಿಗುವಂತೆ Google Maps ನಲ್ಲಿ ಅಂಗಡಿ ಫೋಟೋ ಮತ್ತು ಸಮಯವನ್ನು ಅಪ್‌ಡೇಟ್ ಮಾಡಿ.",
                "where_to_share": "Google Maps & Instagram",
                "why_it_works": "ಹತ್ತಿರದ ಹೊಸ ಜನರು ಸುಲಭವಾಗಿ ನಿಮ್ಮ ಅಂಗಡಿಯನ್ನು ಹುಡುಕಿ ಬರುತ್ತಾರೆ.",
            },
        ]

    if lang == "Hindi":
        return [
            {
                "title": "रोज़ WhatsApp स्टेटस पर फोटो लगाएं",
                "how_to_do_it": f"हर सुबह {prod} की साफ और सुंदर फोटो खींचकर WhatsApp स्टेटस पर डालें और {shop} का दाम व नंबर लिखें।",
                "where_to_share": "WhatsApp Status & Local Groups",
                "why_it_works": "आपके नियमित ग्राहक रोज़ स्टेटस देखकर तुरंत ऑर्डर करने के लिए मैसेज करते हैं।",
            },
            {
                "title": "वीकेंड स्पेशल कॉम्बो या छूट दें",
                "how_to_do_it": f"{goal} के लिए शनिवार और रविवार को {prod} पर छोटा कॉम्बो या 10% छूट दुकान के बोर्ड पर लिखें।",
                "where_to_share": "Shop Board & WhatsApp",
                "why_it_works": "वीकेंड पर परिवार और दोस्त ज़्यादा खरीदारी करते हैं जिससे बिक्री बढ़ती है।",
            },
            {
                "title": "दोस्त को साथ लाने पर छोटा फायदा",
                "how_to_do_it": "जब कोई पुराना ग्राहक अपने दोस्त को लाए, तो दोनों को छोटी छूट या फ्री सैंपल दें।",
                "where_to_share": "In-Shop Word of Mouth",
                "why_it_works": "बिना पैसे खर्च किए आपके इलाके में दुकान का नाम तेजी से फैलता है।",
            },
            {
                "title": "Google Maps पर दुकान की फोटो अपडेट करें",
                "how_to_do_it": f"{loc} में आस-पास खोजने वाले नए लोगों के लिए Google Maps पर अपनी दुकान का नाम, समय और फोटो डालें।",
                "where_to_share": "Google Maps & Instagram",
                "why_it_works": "पास के नए लोग आसानी से आपकी दुकान तक पहुंच जाते हैं।",
            },
        ]

    return [
        {
            "title": "Daily WhatsApp Status Spotlight",
            "how_to_do_it": f"Take one bright photo of {prod} each morning and post it on your WhatsApp Status with the price and {shop}'s location.",
            "where_to_share": "WhatsApp Status & Neighborhood Groups",
            "why_it_works": "Customers who already know your number see it right away and message you to order.",
        },
        {
            "title": f"Weekend Special for {loc}",
            "how_to_do_it": f"To {goal.lower()}, offer a small weekend perk on {prod} (like a free add-on or 10% off) every Saturday and Sunday.",
            "where_to_share": "Shop Chalkboard & Instagram",
            "why_it_works": "Weekend shoppers love trying local specials with friends and family.",
        },
        {
            "title": "Bring-a-Friend Counter Offer",
            "how_to_do_it": "Tell happy customers that if they bring a friend on their next visit, both get ₹25 off or a small free treat.",
            "where_to_share": "In-Shop Counter & Receipts",
            "why_it_works": "Trusted recommendations from neighbors bring loyal new buyers with zero ad cost.",
        },
        {
            "title": "Google Maps & Quick Reel Check-In",
            "how_to_do_it": f"Post 3 fresh photos of {shop} and {prod} on Google Maps and share a 10-second phone video on Instagram.",
            "where_to_share": "Google Maps & Instagram",
            "why_it_works": "Helps people searching nearby in " + loc + " find and trust your shop.",
        },
    ]


def demo_customer_segments(business, products, language="English"):
    btype = (business.get("business_category") or "").lower()
    loc = business["location"]

    if "stationery" in btype:
        groups = [
            ("School Students", "Students", "Need notebooks, pens, art supplies, and exam kits regularly.", "Colorful pens, drawing kits", "After-school visits & parents", "WhatsApp parent groups & school flyers", "Offer a back-to-school value bundle.", 35),
            ("College Students", "Students", "Look for project files, calculators, and budget stationery.", "Budget notebooks & project supplies", "Friend referrals & affordable prices", "Instagram & nearby college boards", "Give 10% student ID discount.", 25),
            ("Teachers & Tutors", "Professionals", "Buy markers, planners, charts, and bulk classroom supplies.", "Whiteboard markers & planners", "Consistent stock & bulk pricing", "WhatsApp broadcast list", "Offer a small teacher pack discount.", 20),
            ("Local Parents", "Families", "Shop for children's craft projects, gifts, and home office items.", "Craft kits & school supplies", "Evening convenience near home", "Shop display & WhatsApp", "Keep ready-made project kits at the counter.", 20),
        ]
    elif "grocery" in btype:
        groups = [
            ("Neighborhood Families", "Families", "Buy daily staples, fresh produce, snacks, and household essentials.", "Fresh vegetables, staples, snacks", "Morning & evening repeat trips", "WhatsApp order list & home delivery", "Offer free doorstep delivery above ₹499.", 40),
            ("Working Professionals", "Working Adults", "Want quick evening pickup of ready snacks, milk, and breakfast items.", "Quick breakfast & ready foods", "Speed & WhatsApp pre-packing", "WhatsApp quick-order message", "Let them WhatsApp a list before leaving work.", 25),
            ("Hostel & PG Students", "Students", "Purchase instant noodles, biscuits, tea, and budget daily packs.", "Instant snacks & budget packs", "Small affordable pack sizes", "Counter posters & UPI offers", "Create an affordable ₹199 student snack pack.", 20),
            ("Senior Citizens", "Local Residents", "Prefer friendly service, reliable quality, and easy phone ordering.", "Fresh milk, fruits & easy delivery", "Phone call orders & home delivery", "Direct phone call & flyers", "Highlight easy call-to-deliver service.", 15),
        ]
    else:
        groups = [
            ("Neighborhood Families", "Families", f"Love trusted local quality and value packs in {loc}.", "Family packs & fresh items", "Weekend outings & celebration orders", "WhatsApp status & word of mouth", "Promote a family combo pack on weekends.", 35),
            ("Working Professionals", "Working Adults", "Look for quick service, quality treats, and convenient pre-orders.", "Quick snacks & quality treats", "Morning/evening commute & office breaks", "Instagram & Google Maps", "Offer a quick weekday combo or pre-order.", 30),
            ("College & School Students", "Students", "Attracted to pocket-friendly prices, snacks, and group hangout deals.", "Affordable combos & trendy items", "After-college visits with friends", "Instagram & friend referrals", "Run a small afternoon student special.", 20),
            ("Celebration & Gift Buyers", "Special Occasions", "Need reliable items for birthdays, festivals, and family gatherings.", "Cakes, gift packs & festive items", "Festivals & special dates", "WhatsApp & Facebook local posts", "Remind customers 3 days before festivals.", 15),
        ]

    if language == "Kannada":
        return [
            {
                "segment_name": f"{name} ({loc})",
                "segment_type": stype,
                "customer_needs": f"ಸ್ಥಳೀಯ {business['business_category']} ಉತ್ಪನ್ನಗಳನ್ನು ನಂಬಿಕೆ ಮತ್ತು ಸರಿಯಾದ ಬೆಲೆಯಲ್ಲಿ ಖರೀದಿಸಲು ಇಷ್ಟಪಡುತ್ತಾರೆ.",
                "interests": interests,
                "buying_behaviour": beh,
                "recommended_channels": chan,
                "marketing_strategy": strat,
                "estimated_share": share,
            }
            for name, stype, _, interests, beh, chan, strat, share in groups
        ]

    if language == "Hindi":
        return [
            {
                "segment_name": f"{name} ({loc})",
                "segment_type": stype,
                "customer_needs": f"आस-पास भरोसेमंद क्वालिटी और सही दाम पर {business['business_category']} के सामान पसंद करते हैं।",
                "interests": interests,
                "buying_behaviour": beh,
                "recommended_channels": chan,
                "marketing_strategy": strat,
                "estimated_share": share,
            }
            for name, stype, _, interests, beh, chan, strat, share in groups
        ]

    return [
        {
            "segment_name": name,
            "segment_type": stype,
            "customer_needs": needs,
            "interests": interests,
            "buying_behaviour": beh,
            "recommended_channels": chan,
            "marketing_strategy": strat,
            "estimated_share": share,
        }
        for name, stype, needs, interests, beh, chan, strat, share in groups
    ]


def demo_promotional_offers(business, params):
    prod = params["product_name"]
    price = float(params.get("product_price") or 500)
    pref = (params.get("preferred_discount") or "").strip()
    lang = params.get("language", "English")

    final_p, pct_label = _compute_discounted_price(price, pref or "10%")
    if final_p == price and price > 0:
        final_p = round(price * 0.9)
        pct_label = "10% off"

    p_str = _format_price(price)
    f_str = _format_price(final_p)
    combo_p = _format_price(round(price * 1.15))

    if lang == "Kannada":
        return [
            {
                "offer_type": "Percentage Discount",
                "offer_title": f"{prod} ಮೇಲೆ {pct_label} ವಿಶೇಷ ರಿಯಾಯಿತಿ",
                "discount_value": f"ಈಗ ₹{f_str} (ಮೂಲ ಬೆಲೆ ₹{p_str})",
                "description": f"ಗ್ರಾಹಕರಿಗೆ {prod} ಅನ್ನು ಕೇವಲ ₹{f_str} ಗೆ ನೀಡಿ ಹೊಸ ಗ್ರಾಹಕರನ್ನು ಆಕರ್ಷಿಸಿ.",
                "target_audience": "ಹೊಸ ಮತ್ತು ನಿಯಮಿತ ಗ್ರಾಹಕರು",
                "validity_period": "7 ದಿನಗಳು",
                "marketing_objective": "ಹೆಚ್ಚು ಆರ್ಡರ್‌ಗಳನ್ನು ಪಡೆಯುವುದು",
                "recommendation_reason": "ಸಣ್ಣ ರಿಯಾಯಿತಿ ಲಾಭವನ್ನು ಕಾಪಾಡುತ್ತಾ ಹೆಚ್ಚು ಜನರನ್ನು ತರುತ್ತದೆ.",
            },
            {
                "offer_type": "Buy 1 Get 1",
                "offer_title": f"{prod} ಜೋಡಿ ಆಫರ್ (Buy 1 Get 1)",
                "discount_value": "1 ಖರೀದಿಸಿದರೆ 1 ಉಚಿತ / ಸಣ್ಣ ಆಡ್-ಆನ್",
                "description": f"ಒಂದು {prod} (₹{p_str}) ಜೊತೆಗೆ ಸಣ್ಣ ಉಚಿತ ವಸ್ತು ಅಥವಾ ಎರಡನೇ ವಸ್ತು ರಿಯಾಯಿತಿಯಲ್ಲಿ ನೀಡಿ.",
                "target_audience": "ಸ್ನೇಹಿತರು ಮತ್ತು ಕುಟುಂಬಗಳು",
                "validity_period": "ಬುಧವಾರ ಮತ್ತು ಗುರುವಾರ",
                "marketing_objective": "ಸ್ಟಾಕ್ ಬೇಗ ಮಾರಾಟ ಮಾಡುವುದು",
                "recommendation_reason": "ನಿಧಾನ ದಿನಗಳಲ್ಲಿ ಅಂಗಡಿಗೆ ಹೆಚ್ಚಿನ ಜನರು ಬರುತ್ತಾರೆ.",
            },
            {
                "offer_type": "Weekend Special",
                "offer_title": f"ವಾರಾಂತ್ಯದ ವಿಶೇಷ: {prod}",
                "discount_value": f"ಶನಿ-ಭಾನು ₹{f_str}",
                "description": f"ಶನಿವಾರ ಮತ್ತು ಭಾನುವಾರ ಭೇಟಿ ನೀಡುವವರಿಗೆ {prod} ವಿಶೇಷ ಬೆಲೆಯಲ್ಲಿ.",
                "target_audience": "ವಾರಾಂತ್ಯದ ಕುಟುಂಬ ಗ್ರಾಹಕರು",
                "validity_period": "ಶನಿವಾರ ಮತ್ತು ಭಾನುವಾರ",
                "marketing_objective": "ವಾರಾಂತ್ಯದ ಮಾರಾಟ ಹೆಚ್ಚಿಸುವುದು",
                "recommendation_reason": "ವಾರಾಂತ್ಯದಲ್ಲಿ ಕುಟುಂಬಗಳು ಹೆಚ್ಚಾಗಿ ಖರೀದಿಸುತ್ತವೆ.",
            },
            {
                "offer_type": "Festival Offer",
                "offer_title": f"ಹಬ್ಬದ ಸಂಭ್ರಮ: {prod} ಪ್ಯಾಕ್",
                "discount_value": "ಉಚಿತ ಗಿಫ್ಟ್ ಪ್ಯಾಕಿಂಗ್ / 10% ಉಳಿತಾಯ",
                "description": f"ಹಬ್ಬದ ಸಮಯದಲ್ಲಿ {prod} ಮೇಲೆ ಆಕರ್ಷಕ ಪ್ಯಾಕಿಂಗ್ ಮತ್ತು ಸಣ್ಣ ಉಳಿತಾಯ.",
                "target_audience": "ಹಬ್ಬದ ಖರೀದಿದಾರರು",
                "validity_period": "ಹಬ್ಬದ ವಾರ",
                "marketing_objective": "ಹಬ್ಬದ ಆರ್ಡರ್‌ಗಳನ್ನು ಹೆಚ್ಚಿಸುವುದು",
                "recommendation_reason": "ಹಬ್ಬಗಳಲ್ಲಿ ಜನರು ಉಡುಗೊರೆಗಾಗಿ ಹುಡುಕುತ್ತಾರೆ.",
            },
            {
                "offer_type": "Combo Offer",
                "offer_title": f"{prod} + ಜೊತೆ ವಸ್ತು ಕಾಂಬೋ",
                "discount_value": f"ಕಾಂಬೋ ಬೆಲೆ ₹{combo_p}",
                "description": f"{prod} (₹{p_str}) ಜೊತೆಗೆ ಮತ್ತೊಂದು ಜನಪ್ರಿಯ ವಸ್ತುವನ್ನು ಸೇರಿಸಿ ಕಾಂಬೋ ಬೆಲೆಯಲ್ಲಿ ನೀಡಿ.",
                "target_audience": "ಎಲ್ಲಾ ಗ್ರಾಹಕರು",
                "validity_period": "ಈ ತಿಂಗಳು ಪೂರ್ತಿ",
                "marketing_objective": "ಪ್ರತಿ ಬಿಲ್ ಮೊತ್ತ ಹೆಚ್ಚಿಸುವುದು",
                "recommendation_reason": "ಬೆಲೆ ಕಡಿತಕ್ಕಿಂತ ಕಾಂಬೋ ಮಾರಾಟದಿಂದ ಲಾಭ ಹೆಚ್ಚಾಗುತ್ತದೆ.",
            },
        ]

    if lang == "Hindi":
        return [
            {
                "offer_type": "Percentage Discount",
                "offer_title": f"{prod} पर {pct_label} की खास छूट",
                "discount_value": f"अब सिर्फ ₹{f_str} (पहले ₹{p_str})",
                "description": f"नए और पुराने ग्राहकों को ₹{f_str} में {prod} देकर आज ही ज़्यादा ऑर्डर पाएं।",
                "target_audience": "सभी स्थानीय ग्राहक",
                "validity_period": "7 दिन",
                "marketing_objective": "जल्दी बिक्री बढ़ाना",
                "recommendation_reason": "छोटी छूट मुनाफा बचाकर ग्राहकों को आकर्षित करती है।",
            },
            {
                "offer_type": "Buy 1 Get 1",
                "offer_title": f"{prod} के साथ 1 पर 1 ऑफर",
                "discount_value": "Buy 1 Get 1 / फ्री छोटा आइटम",
                "description": f"एक {prod} (₹{p_str}) खरीदने पर दूसरा छोटे दाम में या एक छोटा आइटम मुफ्त दें।",
                "target_audience": "दोस्त और परिवार",
                "validity_period": "सोम से गुरु",
                "marketing_objective": "कम भीड़ वाले दिनों में ग्राहक लाना",
                "recommendation_reason": "आसानी से ग्राहक जुड़ते हैं और सामान जल्दी बिकता है।",
            },
            {
                "offer_type": "Weekend Special",
                "offer_title": f"वीकेंड स्पेशल: {prod}",
                "discount_value": f"शनि-रवि ₹{f_str}",
                "description": f"इस शनिवार और रविवार दुकान पर आने वालों के लिए {prod} खास दाम में।",
                "target_audience": "वीकेंड पर आने वाले परिवार",
                "validity_period": "शनिवार और रविवार",
                "marketing_objective": "वीकेंड की बिक्री बढ़ाना",
                "recommendation_reason": "छुट्टी के दिन लोग परिवार के साथ खरीदारी करते हैं।",
            },
            {
                "offer_type": "Festival Offer",
                "offer_title": f"त्योहार स्पेशल {prod} ऑफर",
                "discount_value": "फ्री गिफ्ट पैक + 10% बचत",
                "description": f"त्योहार के मौके पर {prod} के साथ सुंदर पैकिंग और खास बचत।",
                "target_audience": "त्योहार की खरीदारी करने वाले",
                "validity_period": "त्योहार सप्ताह",
                "marketing_objective": "त्योहार के ऑर्डर बढ़ाना",
                "recommendation_reason": "त्योहार पर लोग उपहार के लिए तैयार पैक पसंद करते हैं।",
            },
            {
                "offer_type": "Combo Offer",
                "offer_title": f"{prod} सुपर वैल्यू कॉम्बो",
                "discount_value": f"कॉम्बो सिर्फ ₹{combo_p}",
                "description": f"{prod} (₹{p_str}) के साथ एक छोटा लोकप्रिय आइटम जोड़कर कॉम्बो में बेचें।",
                "target_audience": "नियमित ग्राहक",
                "validity_period": "पूरे महीने",
                "marketing_objective": "हर ग्राहक की खरीदारी बढ़ाना",
                "recommendation_reason": "कॉम्बो से दुकान का मुनाफा भी सुरक्षित रहता है।",
            },
        ]

    return [
        {
            "offer_type": "Percentage Discount",
            "offer_title": f"Simple {pct_label.title()} Off on {prod}",
            "discount_value": f"Now ₹{f_str} (Was ₹{p_str})",
            "description": f"Give customers {pct_label} off on {prod} so they pay ₹{f_str} instead of ₹{p_str}.",
            "target_audience": "New & Walk-in Customers",
            "validity_period": "Valid for 7 days",
            "marketing_objective": "Bring quick orders this week",
            "recommendation_reason": "A gentle discount attracts buyers while keeping your profit safe.",
        },
        {
            "offer_type": "Buy 1 Get 1",
            "offer_title": f"Share & Save: {prod} BOGO Deal",
            "discount_value": "Buy 1 Get 1 / Free Add-On",
            "description": f"Offer 1 free small companion item or half-price 2nd {prod} when bought together.",
            "target_audience": "Friends & Families",
            "validity_period": "Weekdays (Mon–Thu)",
            "marketing_objective": "Fill quieter weekday hours",
            "recommendation_reason": "Encourages customers to bring a friend and doubles item movement.",
        },
        {
            "offer_type": "Weekend Special",
            "offer_title": f"Weekend Treat: {prod} Special",
            "discount_value": f"Sat–Sun Only ₹{f_str}",
            "description": f"Celebrate the weekend with {prod} at a special Sat–Sun price of ₹{f_str}.",
            "target_audience": "Weekend Shoppers",
            "validity_period": "This Saturday & Sunday",
            "marketing_objective": "Boost weekend footfall",
            "recommendation_reason": "Creates urgency without discounting your regular weekday price.",
        },
        {
            "offer_type": "Festival Offer",
            "offer_title": f"Festive Celebration Pack ({prod})",
            "discount_value": f"₹{f_str} + Free Festive Wrap",
            "description": f"Highlight {prod} as a ready-to-gift festive treat with free gift wrapping.",
            "target_audience": "Festival Gift Buyers",
            "validity_period": "Festival Week",
            "marketing_objective": "Capture festival orders",
            "recommendation_reason": "Shoppers happily pay for convenience and thoughtful presentation during festivals.",
        },
        {
            "offer_type": "Combo Offer",
            "offer_title": f"{prod} Value Combo",
            "discount_value": f"Combo at ₹{combo_p}",
            "description": f"Pair {prod} (₹{p_str}) with a popular add-on item so customers feel they get extra value.",
            "target_audience": "Regular Shoppers",
            "validity_period": "All Month",
            "marketing_objective": "Increase average bill per customer",
            "recommendation_reason": "Combos raise your total sales per visit without cutting your main price.",
        },
    ]


def demo_recommendations(business, campaigns, performance_rows, language="English"):
    shop = business["business_name"]
    if performance_rows:
        best = max(performance_rows, key=lambda r: int(r.get("clicks") or 0))
        summary_en = (
            f"Looking at your {len(performance_rows)} saved result(s), '{best['campaign_name']}' "
            f"brought the most customer responses ({best['clicks']} responses, {best['conversions']} sales)."
        )
        summary_kn = (
            f"ನಿಮ್ಮ {len(performance_rows)} ಫಲಿತಾಂಶಗಳಲ್ಲಿ '{best['campaign_name']}' "
            f"ಅತಿ ಹೆಚ್ಚು ಗ್ರಾಹಕ ಪ್ರತಿಕ್ರಿಯೆ ({best['clicks']}) ತಂದಿದೆ."
        )
        summary_hi = (
            f"आपके {len(performance_rows)} परिणामों में '{best['campaign_name']}' "
            f"से सबसे ज़्यादा ग्राहक प्रतिक्रिया ({best['clicks']}) मिली है।"
        )
    else:
        summary_en = f"You have {len(campaigns)} saved plan(s) for {shop}. Start sharing on WhatsApp and log your first responses to see trends."
        summary_kn = f"{shop} ಗಾಗಿ {len(campaigns)} ಯೋಜನೆಗಳಿವೆ. ವಾಟ್ಸಾಪ್‌ನಲ್ಲಿ ಹಂಚಿಕೊಂಡು ನಿಮ್ಮ ಮೊದಲ ಫಲಿತಾಂಶಗಳನ್ನು ಸೇರಿಸಿ."
        summary_hi = f"{shop} के लिए {len(campaigns)} प्लान हैं। WhatsApp पर शेयर करके अपने पहले परिणाम दर्ज करें।"

    if language == "Kannada":
        tips = [
            {"title": "ವಾಟ್ಸಾಪ್‌ನಲ್ಲಿ ನಿಮ್ಮ ಉತ್ಪನ್ನಗಳನ್ನು ಪ್ರಚಾರ ಮಾಡಿ", "explanation": "ವಾರಕ್ಕೆ ಎರಡು ಬಾರಿ ಗ್ರಾಹಕರಿಗೆ ಫೋಟೋ ಮತ್ತು ಬೆಲೆಯೊಂದಿಗೆ ವಾಟ್ಸಾಪ್ ಸಂದೇಶ ಕಳುಹಿಸಿ."},
            {"title": "ವಾರಾಂತ್ಯದ ರಿಯಾಯಿತಿ ನೀಡಿ", "explanation": "ಶನಿವಾರ ಮತ್ತು ಭಾನುವಾರ 10% ಆಫರ್ ಅಥವಾ ಕಾಂಬೋ ನೀಡುವುದರಿಂದ ಕುಟುಂಬಗಳು ಹೆಚ್ಚಾಗಿ ಬರುತ್ತವೆ."},
            {"title": "ನಿಮ್ಮ ಹೊಸ ಉತ್ಪನ್ನಗಳನ್ನು ಪ್ರಚಾರ ಮಾಡಿ", "explanation": "ಹೊಸ ಐಟಂ ಬಂದಾಗ ಅಂಗಡಿ ಕೌಂಟರ್‌ನಲ್ಲಿ ಮತ್ತು ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್‌ನಲ್ಲಿ ತಕ್ಷಣ ತೋರಿಸಿ."},
            {"title": "ಹಬ್ಬದ ಆಫರ್‌ಗಳನ್ನು ರಚಿಸಿ", "explanation": "ಹಬ್ಬಗಳಿಗೆ 3 ದಿನ ಮುಂಚಿತವಾಗಿ ಗಿಫ್ಟ್ ಪ್ಯಾಕ್ ಅಥವಾ ವಿಶೇಷ ಆಫರ್ ಹಂಚಿಕೊಳ್ಳಿ."},
            {"title": "ಆಕರ್ಷಕ ಉತ್ಪನ್ನ ಫೋಟೋಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳಿ", "explanation": "ಬೆಳಕಿನಲ್ಲಿ ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ತೆಗೆದು ಹಾಕಿದರೆ ಹೆಚ್ಚು ಗ್ರಾಹಕರು ಆರ್ಡರ್ ಮಾಡುತ್ತಾರೆ."},
        ]
        summary = summary_kn
    elif language == "Hindi":
        tips = [
            {"title": "WhatsApp पर अपने उत्पाद का प्रचार करें", "explanation": "हफ्ते में दो बार अपने ग्राहकों को साफ फोटो और दाम के साथ WhatsApp मैसेज भेजें।"},
            {"title": "वीकेंड डिस्काउंट ऑफर करें", "explanation": "शनिवार और रविवार को 10% छूट या छोटा कॉम्बो देने से परिवार ज़्यादा खरीदारी करते हैं।"},
            {"title": "अपने नए उत्पादों को हाइलाइट करें", "explanation": "कोई भी नया आइटम आते ही दुकान के बोर्ड और Instagram पर ज़रूर दिखाएं।"},
            {"title": "त्योहार के खास ऑफर बनाएं", "explanation": "त्योहार से 3 दिन पहले ही गिफ्ट पैक या स्पेशल ऑफर शेयर करना शुरू करें।"},
            {"title": "साफ और सुंदर फोटो शेयर करें", "explanation": "दिन की रोशनी में ली गई साफ फोटो देखकर ग्राहक जल्दी भरोसा करते हैं और ऑर्डर करते हैं।"},
        ]
        summary = summary_hi
    else:
        tips = [
            {"title": "Try promoting your products on WhatsApp", "explanation": "Share your ready-made WhatsApp message twice a week on Status and neighborhood groups so regular buyers remember you."},
            {"title": "Offer a weekend discount", "explanation": "A simple Saturday–Sunday 10% off or combo deal encourages families and friends to visit your shop."},
            {"title": "Promote your new products", "explanation": "Whenever you add a new item in My Products, generate an ad for it right away and pin it at your shop counter."},
            {"title": "Create festival offers", "explanation": "Start sharing festive bundles 3–4 days before local festivals when customers are actively looking for gifts and treats."},
            {"title": "Share attractive product photos", "explanation": "Take one bright, clean photo in daylight before posting — good photos get noticeably more customer replies."},
        ]
        summary = summary_en

    return {"summary": summary, "tips": tips}
