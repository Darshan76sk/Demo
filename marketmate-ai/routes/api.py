import csv
import io
import os
import uuid
from flask import Blueprint, jsonify, request, session
from werkzeug.utils import secure_filename

from config import Config
from models import (
    BusinessModel,
    CampaignModel,
    ContentModel,
    CustomerRecordModel,
    NotificationModel,
    OfferModel,
    PerformanceModel,
    ProductModel,
    RecommendationModel,
    SegmentModel,
    UserModel,
)
from routes.auth import login_required
from services.analytics_service import compute_analytics, summarize_customer_records
from services.gemini_service import (
    GeminiServiceError,
    generate_ai_recommendations,
    generate_campaign_plan,
    generate_customer_segments,
    generate_promotional_offers,
    generate_simple_marketing_ideas,
    generate_social_content,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _require_business(user_id):
    biz = BusinessModel.get_by_user(user_id)
    if not biz:
        return None, (
            jsonify({"error": "Please save your Business details under 'My Business' first."}),
            400,
        )
    return biz, None


def _allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def _save_upload(file, prefix):
    if not file or not file.filename:
        return ""
    if not _allowed_file(file.filename):
        raise ValueError("Please upload a PNG, JPG, WEBP, or SVG image.")
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    safe_name = f"{prefix}_{uuid.uuid4().hex[:8]}_{secure_filename(file.filename)}"
    file.save(os.path.join(Config.UPLOAD_FOLDER, safe_name))
    return f"/static/images/uploads/{safe_name}"


def _active_language(user_id, requested_lang=None):
    if requested_lang in ("English", "Kannada", "Hindi"):
        return requested_lang
    if session.get("language") in ("English", "Kannada", "Hindi"):
        return session["language"]
    user = UserModel.get_by_id(user_id)
    return (user.get("default_language") if user else "English") or "English"


# --- LANGUAGE SWITCHER ---
@api_bp.route("/language", methods=["POST"])
@login_required
def set_language():
    user_id = session["user_id"]
    data = request.get_json(force=True)
    lang = data.get("language", "English")
    if lang not in ("English", "Kannada", "Hindi"):
        return jsonify({"error": "Please select English, Kannada, or Hindi."}), 400
    session["language"] = lang
    user = UserModel.get_by_id(user_id)
    if user:
        UserModel.update_settings(
            user_id,
            user["full_name"],
            user["email_notifications"],
            user["weekly_digest"],
            lang,
        )
    return jsonify({"language": lang, "message": f"Language switched to {lang}."})


# --- SIMPLE BUSINESS PROFILE ---
@api_bp.route("/business-profile", methods=["POST"])
@login_required
def save_business_profile():
    user_id = session["user_id"]
    form = request.form
    bname = (form.get("business_name") or "").strip()
    btype = (form.get("business_category") or "").strip()
    loc = (form.get("location") or "").strip()
    phone = (form.get("contact_phone") or "").strip()

    if not bname or not btype or not loc or not phone:
        return jsonify({"error": "Please fill in Business name, Business type, Shop location, and Contact number."}), 400

    existing = BusinessModel.get_by_user(user_id)
    data = {
        "business_name": bname,
        "business_category": btype,
        "location": loc,
        "contact_phone": phone,
        "business_description": (form.get("business_description") or (existing["business_description"] if existing else f"{bname} is a local {btype} in {loc}.")).strip(),
        "target_audience": (form.get("target_audience") or (existing["target_audience"] if existing else f"Local customers in {loc}")).strip(),
        "contact_email": (form.get("contact_email") or (existing["contact_email"] if existing else "")).strip(),
        "website_url": "",
        "instagram_url": "",
        "facebook_url": "",
        "whatsapp_number": phone,
        "linkedin_url": "",
        "monthly_budget": 2000,
        "logo_path": existing.get("logo_path", "") if existing else "",
    }
    biz_id = BusinessModel.upsert(user_id, data)
    return jsonify({"message": "Your business profile has been saved!", "business_id": biz_id, "business": BusinessModel.get_by_user(user_id)})


# --- SIMPLE PRODUCTS ---
@api_bp.route("/products", methods=["GET", "POST"])
@login_required
def handle_products():
    user_id = session["user_id"]
    if request.method == "GET":
        return jsonify({"products": ProductModel.list_by_user(user_id)})

    biz, err = _require_business(user_id)
    if err:
        return err

    if request.content_type and "multipart/form-data" in request.content_type:
        name = (request.form.get("name") or "").strip()
        price = request.form.get("price") or 0
        desc = (request.form.get("description") or "").strip()
        img_file = request.files.get("image")
        try:
            image_path = _save_upload(img_file, f"prod_{user_id}")
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
    else:
        data = request.get_json(force=True)
        name = (data.get("name") or "").strip()
        price = data.get("price") or 0
        desc = (data.get("description") or "").strip()
        image_path = ""

    if not name or not desc:
        return jsonify({"error": "Please enter product name and a short description."}), 400

    prod_id = ProductModel.create(
        user_id,
        biz["id"],
        {
            "name": name,
            "category": biz["business_category"],
            "price": float(price),
            "description": desc,
            "target_audience": biz["target_audience"],
            "image_path": image_path,
        },
    )
    return jsonify({"message": "Product added!", "id": prod_id, "products": ProductModel.list_by_user(user_id)}), 201


@api_bp.route("/products/<int:prod_id>", methods=["PUT", "POST", "DELETE"])
@login_required
def modify_product(prod_id):
    user_id = session["user_id"]
    if request.method == "DELETE":
        ProductModel.delete(prod_id, user_id)
        return jsonify({"message": "Product deleted."})

    if request.content_type and "multipart/form-data" in request.content_type:
        name = (request.form.get("name") or "").strip()
        price = float(request.form.get("price") or 0)
        desc = (request.form.get("description") or "").strip()
        try:
            image_path = _save_upload(request.files.get("image"), f"prod_{user_id}")
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
    else:
        data = request.get_json(force=True)
        name = (data.get("name") or "").strip()
        price = float(data.get("price") or 0)
        desc = (data.get("description") or "").strip()
        image_path = ""

    if not name or not desc:
        return jsonify({"error": "Product name and short description are required."}), 400

    ProductModel.update(
        prod_id,
        user_id,
        {"name": name, "price": price, "description": desc, "image_path": image_path},
    )
    return jsonify({"message": "Product updated!", "products": ProductModel.list_by_user(user_id)})


# --- AI ADVERTISEMENT CREATOR ---
@api_bp.route("/content/generate", methods=["POST"])
@login_required
def api_generate_content():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err

    data = request.get_json(force=True)
    if not (data.get("product_name") or "").strip():
        return jsonify({"error": "Please enter or choose a product name."}), 400

    lang = _active_language(user_id, data.get("language"))
    params = {
        "product_name": data["product_name"].strip(),
        "product_price": float(data.get("product_price") or 0),
        "offer_text": (data.get("offer_text") or "").strip(),
        "product_description": (data.get("product_description") or "").strip(),
        "language": lang,
    }
    try:
        ad, engine, note = generate_social_content(biz, params)
        return jsonify({"ad": ad, "engine": engine, "mode_note": note, "language": lang, "model": Config.GEMINI_MODEL})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/content", methods=["GET", "POST"])
@login_required
def handle_saved_content():
    user_id = session["user_id"]
    if request.method == "GET":
        return jsonify({"contents": ContentModel.list_by_user(user_id)})

    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    cid = ContentModel.create(
        user_id,
        biz["id"],
        {
            "product_name": data.get("product_name", "Shop Item"),
            "platform": "WhatsApp / Instagram / Facebook",
            "content_type": "Advertisement",
            "objective": data.get("offer_text") or "Promote Product",
            "language": data.get("language") or _active_language(user_id),
            "tone": "Friendly",
            "headline": data.get("headline", "Special Offer"),
            "caption": data.get("whatsapp_message", ""),
            "promotional_description": data.get("product_description", ""),
            "ad_copy": f"Instagram: {data.get('instagram_caption', '')}\nFacebook: {data.get('facebook_ad', '')}",
            "hashtags": data.get("hashtags", ""),
            "cta": data.get("offer_text") or "Visit or message us today!",
            "festival_angle": "",
        },
    )
    return jsonify({"message": "Advertisement saved!", "id": cid, "contents": ContentModel.list_by_user(user_id)}), 201


@api_bp.route("/content/<int:content_id>", methods=["PUT", "DELETE"])
@login_required
def modify_saved_content(content_id):
    user_id = session["user_id"]
    if request.method == "DELETE":
        ContentModel.delete(content_id, user_id)
        return jsonify({"message": "Advertisement deleted."})
    data = request.get_json(force=True)
    ContentModel.update(content_id, user_id, data)
    return jsonify({"message": "Advertisement updated."})


# --- SIMPLE MARKETING IDEAS ---
@api_bp.route("/ideas/generate", methods=["POST"])
@login_required
def api_generate_ideas():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    goal = (data.get("goal") or "Get more customers").strip()
    lang = _active_language(user_id, data.get("language"))
    try:
        ideas, engine, note = generate_simple_marketing_ideas(
            biz,
            {"goal": goal, "product_name": (data.get("product_name") or "").strip(), "language": lang},
        )
        return jsonify({"ideas": ideas, "engine": engine, "mode_note": note, "goal": goal, "language": lang})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/campaigns/generate", methods=["POST"])
@login_required
def api_generate_campaign():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    try:
        plan = generate_campaign_plan(biz, data)
        return jsonify({"plan": plan})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/campaigns", methods=["GET", "POST"])
@login_required
def handle_campaigns():
    user_id = session["user_id"]
    if request.method == "GET":
        return jsonify({"campaigns": CampaignModel.list_by_user(user_id)})
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    if not (data.get("campaign_name") or "").strip():
        return jsonify({"error": "Please enter an idea or campaign title."}), 400
    cid = CampaignModel.create(
        user_id,
        biz["id"],
        {
            "campaign_name": data["campaign_name"].strip(),
            "product_name": data.get("product_name") or biz["business_name"],
            "product_price": float(data.get("product_price") or 0),
            "objective": data.get("objective") or "Get more customers",
            "target_audience": data.get("target_audience") or biz["target_audience"],
            "channels": data.get("channels") or "WhatsApp & Shop Counter",
            "strategy": data.get("strategy") or "",
            "promotional_ideas": data.get("promotional_ideas") or "",
            "budget": float(data.get("budget") or 0),
            "duration_days": int(data.get("duration_days") or 7),
            "expected_kpis": data.get("expected_kpis") or "Customer messages and shop visits",
            "status": data.get("status") or "Active",
            "data_source": "Saved Idea",
        },
    )
    return jsonify({"message": "Marketing idea saved!", "id": cid, "campaigns": CampaignModel.list_by_user(user_id)}), 201


@api_bp.route("/campaigns/<int:campaign_id>", methods=["PUT", "DELETE"])
@login_required
def modify_campaign(campaign_id):
    user_id = session["user_id"]
    if request.method == "DELETE":
        CampaignModel.delete(campaign_id, user_id)
        return jsonify({"message": "Marketing idea removed."})
    data = request.get_json(force=True)
    CampaignModel.update(campaign_id, user_id, data)
    return jsonify({"message": "Updated!"})


# --- CUSTOMER SUGGESTIONS ---
@api_bp.route("/segmentation/generate", methods=["POST"])
@login_required
def api_generate_segments():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    products = ProductModel.list_by_user(user_id)
    records = CustomerRecordModel.list_by_user(user_id)
    lang = _active_language(user_id)
    try:
        segments, engine, note = generate_customer_segments(biz, products, records, language=lang)
        SegmentModel.replace_ai_segments(user_id, biz["id"], segments)
        return jsonify({"message": "Customer suggestions ready!", "engine": engine, "mode_note": note, "segments": SegmentModel.list_by_user(user_id)})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/customer-records", methods=["POST"])
@login_required
def add_customer_record():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    if not (data.get("customer_label") or "").strip():
        return jsonify({"error": "Please enter a customer name or label."}), 400
    CustomerRecordModel.create(user_id, biz["id"], data)
    records = CustomerRecordModel.list_by_user(user_id)
    return jsonify({"message": "Customer added.", "records": records, "summary": summarize_customer_records(records)}), 201


@api_bp.route("/customer-records/upload-csv", methods=["POST"])
@login_required
def upload_customers_csv():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "Please choose a CSV file."}), 400
    try:
        text = file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        count = 0
        for row in reader:
            CustomerRecordModel.create(
                user_id,
                biz["id"],
                {
                    "customer_label": (row.get("customer_label") or row.get("name") or f"Customer #{count+1}").strip(),
                    "age_group": (row.get("age_group") or "Adult").strip(),
                    "occupation_group": (row.get("occupation_group") or row.get("segment") or "Local customers").strip(),
                    "avg_spend": float(row.get("avg_spend") or 0),
                    "preferred_channel": (row.get("preferred_channel") or "WhatsApp").strip(),
                    "data_origin": "CSV Upload",
                },
            )
            count += 1
        records = CustomerRecordModel.list_by_user(user_id)
        return jsonify({"message": f"Added {count} customers.", "records": records, "summary": summarize_customer_records(records)})
    except Exception as exc:
        return jsonify({"error": f"Could not read CSV file: {exc}"}), 400


@api_bp.route("/customer-records/<int:record_id>", methods=["DELETE"])
@login_required
def delete_customer_record(record_id):
    user_id = session["user_id"]
    CustomerRecordModel.delete(record_id, user_id)
    return jsonify({"message": "Removed."})


# --- OFFERS & DISCOUNTS ---
@api_bp.route("/offers/generate", methods=["POST"])
@login_required
def api_generate_offers():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    if not (data.get("product_name") or "").strip():
        return jsonify({"error": "Please enter a product name."}), 400
    products = ProductModel.list_by_user(user_id)
    lang = _active_language(user_id, data.get("language"))
    try:
        offers, engine, note = generate_promotional_offers(
            biz,
            products,
            {
                "product_name": data["product_name"].strip(),
                "product_price": float(data.get("product_price") or 0),
                "preferred_discount": (data.get("preferred_discount") or "").strip(),
                "language": lang,
            },
        )
        return jsonify({"offers": offers, "engine": engine, "mode_note": note})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/offers", methods=["GET", "POST"])
@login_required
def handle_offers():
    user_id = session["user_id"]
    if request.method == "GET":
        return jsonify({"offers": OfferModel.list_by_user(user_id)})
    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    oid = OfferModel.create(user_id, biz["id"], data)
    return jsonify({"message": "Offer saved to your shop list!", "id": oid}), 201


@api_bp.route("/offers/<int:offer_id>", methods=["DELETE"])
@login_required
def delete_offer(offer_id):
    OfferModel.delete(offer_id, session["user_id"])
    return jsonify({"message": "Offer removed."})


# --- SIMPLE BUSINESS RESULTS & TIPS ---
@api_bp.route("/analytics/performance", methods=["GET", "POST"])
@login_required
def handle_performance():
    user_id = session["user_id"]
    if request.method == "GET":
        campaigns = CampaignModel.list_by_user(user_id)
        perf = PerformanceModel.list_by_user(user_id)
        return jsonify({"rows": perf, "analytics": compute_analytics(campaigns, perf, ContentModel.list_by_user(user_id), OfferModel.list_by_user(user_id))})

    biz, err = _require_business(user_id)
    if err:
        return err
    data = request.get_json(force=True)
    if not (data.get("campaign_name") or "").strip():
        return jsonify({"error": "Please enter an offer or promotion name."}), 400

    PerformanceModel.create(
        user_id,
        biz["id"],
        {
            "campaign_name": data["campaign_name"].strip(),
            "report_month": (data.get("report_month") or "2026-12").strip(),
            "platform": (data.get("platform") or "WhatsApp").strip(),
            "reach": int(data.get("reach") or 0),
            "impressions": int(data.get("impressions") or data.get("reach") or 0),
            "clicks": int(data.get("clicks") or 0),
            "leads": int(data.get("leads") or 0),
            "conversions": int(data.get("conversions") or 0),
            "spend": float(data.get("spend") or 0),
            "revenue": float(data.get("revenue") or 0),
            "data_label": "Manual Entry",
        },
    )
    campaigns = CampaignModel.list_by_user(user_id)
    perf = PerformanceModel.list_by_user(user_id)
    return jsonify({"message": "Result saved!", "rows": perf, "analytics": compute_analytics(campaigns, perf)}), 201


@api_bp.route("/analytics/performance/<int:perf_id>", methods=["DELETE"])
@login_required
def delete_performance(perf_id):
    PerformanceModel.delete(perf_id, session["user_id"])
    return jsonify({"message": "Result removed."})


@api_bp.route("/recommendations/analyze", methods=["POST"])
@login_required
def api_analyze_recommendations():
    user_id = session["user_id"]
    biz, err = _require_business(user_id)
    if err:
        return err
    campaigns = CampaignModel.list_by_user(user_id)
    perf = PerformanceModel.list_by_user(user_id)
    lang = _active_language(user_id)
    try:
        result, engine, note = generate_ai_recommendations(biz, campaigns, perf, language=lang)
        result["analyzed_campaigns_count"] = len(perf)
        RecommendationModel.create(user_id, biz["id"], result)
        return jsonify({"recommendation": result, "engine": engine, "mode_note": note})
    except GeminiServiceError as exc:
        return jsonify({"error": exc.message, "setup_required": exc.setup_required}), exc.status_code


@api_bp.route("/gemini-key", methods=["POST"])
@login_required
def save_gemini_key():
    """Validate and save GEMINI_API_KEY server-side into .env without exposing it back to the client."""
    import re
    from pathlib import Path
    import requests as http_req

    data = request.get_json(force=True)
    key = (data.get("api_key") or "").strip()
    if not key:
        return jsonify({"error": "Please paste a valid Gemini API key."}), 400

    # Quick live validation against Gemini API
    try:
        test_url = f"https://generativelanguage.googleapis.com/v1beta/models/{Config.GEMINI_MODEL}:generateContent?key={key}"
        resp = http_req.post(
            test_url,
            json={"contents": [{"parts": [{"text": "Reply with OK"}]}]},
            timeout=10,
        )
        if resp.status_code in (400, 401, 403):
            return jsonify({"error": "Google Gemini rejected that API key. Please check it and try again."}), 400
    except Exception as exc:
        return jsonify({"error": f"Could not verify key with Google Gemini ({exc})."}), 502

    env_path = Path(__file__).resolve().parent.parent / ".env"
    try:
        content = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
        if re.search(r"^GEMINI_API_KEY=.*$", content, flags=re.M):
            content = re.sub(r"^GEMINI_API_KEY=.*$", f"GEMINI_API_KEY={key}", content, flags=re.M)
        else:
            content += f"\nGEMINI_API_KEY={key}\n"
        env_path.write_text(content, encoding="utf-8")
    except OSError:
        if Config.IS_VERCEL:
            os.environ["GEMINI_API_KEY"] = key
            Config.GEMINI_API_KEY = key
            return jsonify({"message": "Gemini API key verified for this serverless instance! Add GEMINI_API_KEY in Vercel Environment Variables to persist across all deployments."})
        raise

    os.environ["GEMINI_API_KEY"] = key
    Config.GEMINI_API_KEY = key
    return jsonify({"message": "Google Gemini API key verified and saved to server .env! Live Gemini AI is now active."})


@api_bp.route("/notifications/read", methods=["POST"])
@login_required
def mark_notifications_read():
    NotificationModel.mark_all_read(session["user_id"])
    return jsonify({"ok": True})


@api_bp.route("/sample-data/load", methods=["POST"])
@login_required
def load_sample_data():
    """Loads clearly labeled sample shop data so a beginner can test the charts."""
    user_id = session["user_id"]
    biz = BusinessModel.get_by_user(user_id)
    if not biz:
        biz_id = BusinessModel.upsert(
            user_id,
            {
                "business_name": "Lakshmi Home Bakery",
                "business_category": "Bakery & Café",
                "business_description": "Fresh cakes, cookies, and snacks made daily.",
                "location": "MG Road, Bengaluru",
                "contact_phone": "98765 43210",
                "target_audience": "Families, students, and neighborhood shoppers",
                "monthly_budget": 2000,
            },
        )
    else:
        biz_id = biz["id"]

    if not ProductModel.list_by_user(user_id):
        ProductModel.create(
            user_id,
            biz_id,
            {
                "name": "Chocolate Cake",
                "category": "Bakery",
                "price": 500,
                "description": "Fresh 500g eggless chocolate truffle cake.",
                "target_audience": "Families & celebrations",
            },
        )

    if not CampaignModel.list_by_user(user_id):
        CampaignModel.create(
            user_id,
            biz_id,
            {
                "campaign_name": "Weekend Cake Special",
                "product_name": "Chocolate Cake",
                "product_price": 500,
                "objective": "Get more customers",
                "target_audience": "Local families",
                "channels": "WhatsApp & Instagram",
                "strategy": "Send a Friday evening WhatsApp status with 10% off.",
                "promotional_ideas": "Free birthday candle pack",
                "budget": 500,
                "duration_days": 3,
                "expected_kpis": "More weekend orders",
                "status": "Active",
                "data_source": "Sample Data",
            },
        )

    if not PerformanceModel.list_by_user(user_id):
        PerformanceModel.create(
            user_id,
            biz_id,
            {
                "campaign_name": "Previous Weekday Post",
                "report_month": "2026-11",
                "platform": "Instagram",
                "reach": 320,
                "impressions": 320,
                "clicks": 18,
                "leads": 10,
                "conversions": 4,
                "spend": 0,
                "revenue": 1800,
                "data_label": "Sample Data",
            },
        )
        PerformanceModel.create(
            user_id,
            biz_id,
            {
                "campaign_name": "Weekend Cake Offer",
                "report_month": "2026-12",
                "platform": "WhatsApp",
                "reach": 540,
                "impressions": 540,
                "clicks": 42,
                "leads": 25,
                "conversions": 12,
                "spend": 0,
                "revenue": 5400,
                "data_label": "Sample Data",
            },
        )

    return jsonify({"message": "Sample data added (clearly marked as Sample Data)."})
