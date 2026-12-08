import json
import re
import requests
from config import Config
from services.demo_ai_engine import (
    demo_customer_segments,
    demo_marketing_ideas,
    demo_promotional_offers,
    demo_recommendations,
    demo_social_content,
)


class GeminiServiceError(Exception):
    def __init__(self, message, status_code=503, setup_required=False):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.setup_required = setup_required


def is_gemini_configured():
    key = Config.GEMINI_API_KEY
    return bool(key and key != "your_gemini_api_key_here")


def _extract_json(text):
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    return json.loads(cleaned)


def _call_gemini(prompt, required_keys):
    """Execute a validated request to Google Gemini API using server-side env credentials only."""
    if not is_gemini_configured():
        raise GeminiServiceError(
            "Gemini AI key is not set in .env.",
            status_code=503,
            setup_required=True,
        )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{Config.GEMINI_MODEL}:generateContent"
    )
    try:
        resp = requests.post(
            f"{url}?key={Config.GEMINI_API_KEY}",
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.65,
                    "responseMimeType": "application/json",
                },
            },
            timeout=Config.GEMINI_TIMEOUT,
        )
    except requests.Timeout as exc:
        raise GeminiServiceError(
            f"Gemini timed out after {Config.GEMINI_TIMEOUT}s.",
            status_code=504,
        ) from exc
    except requests.RequestException as exc:
        raise GeminiServiceError(
            f"Could not reach Google Gemini ({exc}).",
            status_code=502,
        ) from exc

    if resp.status_code in (400, 401, 403):
        raise GeminiServiceError(
            "Your GEMINI_API_KEY was rejected by Google Gemini.",
            status_code=401,
            setup_required=True,
        )
    if resp.status_code == 429:
        raise GeminiServiceError("Gemini API rate limit reached.", status_code=429)
    if resp.status_code != 200:
        raise GeminiServiceError(f"Gemini returned HTTP {resp.status_code}.", status_code=502)

    try:
        payload = resp.json()
        raw_text = payload["candidates"][0]["content"]["parts"][0]["text"]
        parsed = _extract_json(raw_text)
    except Exception as exc:
        raise GeminiServiceError(f"Malformed Gemini response ({exc}).", status_code=502) from exc

    for key in required_keys:
        if key not in parsed:
            raise GeminiServiceError(f"Gemini reply missed '{key}'.", status_code=502)
    return parsed


def generate_social_content(business, params):
    """Return (ad_dict, engine_mode, note)."""
    lang = params.get("language", "English")
    offer_text = params.get("offer_text") or "No discount"
    price_val = params.get("product_price") or 0

    prompt = f"""
You are a helpful assistant writing simple, friendly advertisements for a local shopkeeper.
Write EVERYTHING in {lang}. Use warm, simple everyday words that neighborhood customers love. Do NOT use marketing jargon.

Shop Name: {business['business_name']}
Shop Type: {business['business_category']}
Location: {business['location']}
Contact Number: {business.get('contact_phone', '')}

Product: {params['product_name']}
Original Price: ₹{price_val}
Offer / Discount: {offer_text}
Product Details: {params.get('product_description', '')}

If a percentage or amount discount is given (for example ₹500 with 10% discount -> ₹450), calculate and mention the final discounted price clearly!

Return ONLY valid JSON with these exact keys:
- "headline": short catchy ad title
- "whatsapp_message": friendly ready-to-forward WhatsApp message with shop name, price/offer, and how to order
- "instagram_caption": engaging Instagram caption
- "facebook_ad": clear Facebook post for local customers
- "product_description": catchy 1-2 sentence product description
- "hashtags": 5-8 simple hashtags
"""
    try:
        data = _call_gemini(
            prompt,
            ["headline", "whatsapp_message", "instagram_caption", "facebook_ad", "product_description", "hashtags"],
        )
        return data, "gemini", "Generated live with Google Gemini AI."
    except GeminiServiceError as exc:
        if not Config.ENABLE_DEMO_FALLBACK:
            raise
        return (
            demo_social_content(business, params),
            "demo-assistant",
            f"Built-in Smart Demo Mode active ({exc.message} Add GEMINI_API_KEY in .env for live Gemini).",
        )


def generate_simple_marketing_ideas(business, params):
    """Return (ideas_list, engine_mode, note)."""
    lang = params.get("language", "English")
    prompt = f"""
You are advising a friendly local shopkeeper who has no digital marketing experience.
Write EVERYTHING in {lang} using very simple, everyday words. Avoid all marketing jargon.

Shop Name: {business['business_name']} ({business['business_category']})
Location: {business['location']}
Product Focus: {params.get('product_name') or 'All shop items'}
Shopkeeper Goal: {params['goal']}

Give 4 practical, low-cost marketing ideas this shopkeeper can actually do this week.
Return ONLY valid JSON with key "ideas" containing an array of 4 objects, each with:
- "title": short 3-6 word idea title
- "how_to_do_it": simple 2-sentence explanation of what to do step by step
- "where_to_share": e.g. "WhatsApp & Shop Counter", "Instagram & Neighborhood Groups", "Weekend Customers"
- "why_it_works": simple 1-sentence reason why customers will like it
"""
    try:
        data = _call_gemini(prompt, ["ideas"])
        if not isinstance(data["ideas"], list) or not data["ideas"]:
            raise GeminiServiceError("AI returned empty ideas.", status_code=502)
        return data["ideas"][:5], "gemini", "Generated live with Google Gemini AI."
    except GeminiServiceError as exc:
        if not Config.ENABLE_DEMO_FALLBACK:
            raise
        return (
            demo_marketing_ideas(business, params),
            "demo-assistant",
            f"Built-in Smart Demo Mode active ({exc.message} Add GEMINI_API_KEY in .env for live Gemini).",
        )


def generate_campaign_plan(business, params):
    ideas, _, _ = generate_simple_marketing_ideas(
        business,
        {
            "goal": params.get("objective", "Get more customers"),
            "product_name": params.get("product_name", ""),
            "language": params.get("language", "English"),
        },
    )
    first = ideas[0]
    return {
        "campaign_name": first["title"],
        "strategy": first["how_to_do_it"],
        "target_audience": params.get("target_audience") or business["target_audience"],
        "channels": first["where_to_share"],
        "promotional_ideas": first["why_it_works"],
        "suggested_budget": float(params.get("budget") or 1000),
        "duration_days": int(params.get("duration_days") or 7),
        "expected_kpis": "Track customer messages and walk-in orders",
    }


def generate_customer_segments(business, products, customer_records, language="English"):
    """Return (segments_list, engine_mode, note)."""
    product_list = ", ".join(f"{p['name']} (₹{p['price']})" for p in products) or "General shop products"
    prompt = f"""
You are helping a local shopkeeper understand who might buy from their shop.
Write EVERYTHING in {language} using simple, everyday words.

Shop Name: {business['business_name']}
Shop Type: {business['business_category']}
Location: {business['location']}
Products Sold: {product_list}

Suggest 4 everyday groups of people who are likely to buy from this shop (for example: School students, College students, Teachers, Parents, Working people, Neighborhood families, Weekend shoppers).
Return ONLY valid JSON with key "segments" containing 4 objects whose "estimated_share" integers sum to 100.
Each object MUST have:
- "segment_name": simple name of the customer group
- "segment_type": short label
- "customer_needs": simple 1-2 sentence explanation of WHY this group would be interested in these products
- "interests": what they usually look for
- "buying_behaviour": when and how they usually buy
- "recommended_channels": easiest way to reach them
- "marketing_strategy": one simple tip to attract them
- "estimated_share": integer percentage
"""
    try:
        data = _call_gemini(prompt, ["segments"])
        if not isinstance(data["segments"], list) or not data["segments"]:
            raise GeminiServiceError("AI returned empty customer suggestions.", status_code=502)
        return data["segments"][:4], "gemini", "Generated live with Google Gemini AI."
    except GeminiServiceError as exc:
        if not Config.ENABLE_DEMO_FALLBACK:
            raise
        return (
            demo_customer_segments(business, products, language=language),
            "demo-assistant",
            f"Built-in Smart Demo Mode active ({exc.message} Add GEMINI_API_KEY in .env for live Gemini).",
        )


def generate_promotional_offers(business, products, params):
    """Return (offers_list, engine_mode, note)."""
    lang = params.get("language", "English")
    price = float(params.get("product_price") or 0)
    pref = (params.get("preferred_discount") or "Optional - suggest sensible options").strip()

    prompt = f"""
You are helping a local shopkeeper design simple, attractive offers for their product.
Write EVERYTHING in {lang} in plain, friendly language.

Shop Name: {business['business_name']} ({business['business_category']})
Product Name: {params['product_name']}
Product Price: ₹{price}
Shopkeeper's Preferred Discount (optional): {pref}

Generate 5 simple offer ideas covering these types:
1. 10% discount (or preferred discount if specified)
2. Buy 1 Get 1
3. Weekend special
4. Festival offer
5. Combo offer

For each offer, calculate the final customer price if applicable so the shopkeeper can see it immediately.
Return ONLY valid JSON with key "offers" containing 5 objects, each with:
- "offer_type": one of "Percentage Discount", "Buy 1 Get 1", "Weekend Special", "Festival Offer", "Combo Offer"
- "offer_title": short attractive offer headline
- "discount_value": clear discount/final price tag (e.g., "10% Off (Now ₹450)" or "Buy 1 Get 1 Free")
- "description": 1-2 simple sentences explaining the offer for customers
- "target_audience": who will love this offer
- "validity_period": e.g., "This Saturday & Sunday" or "7 Days"
- "marketing_objective": simple goal
- "recommendation_reason": 1 simple sentence explaining why this helps the shop without hurting profits
"""
    try:
        data = _call_gemini(prompt, ["offers"])
        if not isinstance(data["offers"], list) or not data["offers"]:
            raise GeminiServiceError("AI returned empty offers.", status_code=502)
        return data["offers"][:5], "gemini", "Generated live with Google Gemini AI."
    except GeminiServiceError as exc:
        if not Config.ENABLE_DEMO_FALLBACK:
            raise
        return (
            demo_promotional_offers(business, params),
            "demo-assistant",
            f"Built-in Smart Demo Mode active ({exc.message} Add GEMINI_API_KEY in .env for live Gemini).",
        )


def generate_ai_recommendations(business, campaigns, performance_rows, language="English"):
    """Return (recommendation_dict, engine_mode, note)."""
    if not performance_rows and not campaigns:
        raise GeminiServiceError(
            "Please add at least one product, marketing idea, or shop result first so we can give tailored tips.",
            status_code=400,
        )

    compact_metrics = [
        {
            "name": r["campaign_name"],
            "platform": r["platform"],
            "people_reached": r["reach"],
            "responses_or_clicks": r["clicks"],
            "sales_or_orders": r["conversions"],
            "data_label": r["data_label"],
        }
        for r in performance_rows
    ]

    prompt = f"""
You are a helpful advisor talking to a local shopkeeper with zero marketing background.
Write EVERYTHING in {language} using simple, friendly words. Never use jargon like ROAS, CTR, CPA, or attribution.
Only mention numbers that actually exist in the input below; never invent fake results.

Shop Name: {business['business_name']} ({business['business_category']}) in {business['location']}
Saved Plans/Ideas Count: {len(campaigns)}
Entered Results: {json.dumps(compact_metrics)}

Return ONLY valid JSON with these exact keys:
- "performance_summary": 2 simple sentences summarizing what has been tried so far and which promotion got the best customer response
- "simple_tips": array of 5 objects, each with "title" and "explanation"
"""
    try:
        data = _call_gemini(prompt, ["performance_summary", "simple_tips"])
        tips = data.get("simple_tips") or []
        summary = data["performance_summary"]
        engine = "gemini"
        note = "Generated live with Google Gemini AI."
    except GeminiServiceError as exc:
        if not Config.ENABLE_DEMO_FALLBACK:
            raise
        demo = demo_recommendations(business, campaigns, performance_rows, language=language)
        tips = demo["tips"]
        summary = demo["summary"]
        engine = "demo-assistant"
        note = f"Built-in Smart Demo Mode active ({exc.message} Add GEMINI_API_KEY in .env for live Gemini)."

    tips_text = "\n".join(f"• {t.get('title','')}: {t.get('explanation','')}" for t in tips)
    return (
        {
            "performance_summary": summary,
            "successful_campaigns": json.dumps(tips),
            "poor_campaigns": "",
            "identified_issues": "",
            "audience_recommendations": tips_text,
            "content_recommendations": "",
            "platform_recommendations": "",
            "budget_adjustments": "",
            "strategy_improvements": "",
            "future_opportunities": "",
        },
        engine,
        note,
    )
