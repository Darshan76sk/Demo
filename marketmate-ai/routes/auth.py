from functools import wraps
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from models import (
    BusinessModel,
    CampaignModel,
    ContentModel,
    NotificationModel,
    OfferModel,
    PerformanceModel,
    ProductModel,
    SegmentModel,
    UserModel,
)
from services.demo_ai_engine import demo_customer_segments

auth_bp = Blueprint("auth", __name__)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required. Please log in."}), 401
            flash("Please log in to access your MarketMate AI workspace.", "warning")
            return redirect(url_for("auth.login"))
        user = UserModel.get_by_id(user_id)
        if not user:
            session.clear()
            if request.path.startswith("/api/"):
                return jsonify({"error": "Session expired. Please log in again."}), 401
            return redirect(url_for("auth.login"))
        return fn(*args, **kwargs)

    return wrapper


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("pages.dashboard"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""

        if len(full_name) < 2:
            flash("Please enter your full name.", "danger")
            return render_template("register.html")
        if "@" not in email or "." not in email:
            flash("Please enter a valid email address.", "danger")
            return render_template("register.html")
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")
        if UserModel.get_by_email(email):
            flash("An account with this email already exists. Please log in.", "warning")
            return redirect(url_for("auth.login"))

        pw_hash = generate_password_hash(password)
        user_id = UserModel.create(full_name, email, pw_hash)
        NotificationModel.create(
            user_id,
            "Welcome to MarketMate AI!",
            "Complete your Business Profile first so Gemini AI can tailor your marketing campaigns and content.",
            "info",
        )
        session["user_id"] = user_id
        session["user_name"] = full_name
        flash("Account created successfully! Set up your business profile to begin.", "success")
        return redirect(url_for("pages.business_profile"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("pages.dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = UserModel.get_by_email(email)
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        flash(f"Welcome back, {user['full_name']}!", "success")
        return redirect(url_for("pages.dashboard"))

    return render_template("login.html")


@auth_bp.route("/demo-login", methods=["POST"])
def demo_login():
    """One-click demo account login pre-loaded with Lakshmi Bakery for live presentations."""
    demo_email = "demo@marketmate.local"
    user = UserModel.get_by_email(demo_email)
    if not user:
        user_id = UserModel.create("Lakshmi Devi (Demo Shop)", demo_email, generate_password_hash("demo1234"))
    else:
        user_id = user["id"]

    biz = BusinessModel.get_by_user(user_id)
    if not biz:
        biz_id = BusinessModel.upsert(
            user_id,
            {
                "business_name": "Lakshmi Home Bakery",
                "business_category": "Bakery / Café",
                "business_description": "Fresh eggless cakes, cookies, and evening snacks made daily.",
                "location": "MG Road, Bengaluru",
                "contact_phone": "98765 43210",
                "target_audience": "Local families, students, and office neighbors",
                "monthly_budget": 2000,
            },
        )
        biz = BusinessModel.get_by_user(user_id)
    else:
        biz_id = biz["id"]

    if not ProductModel.list_by_user(user_id):
        ProductModel.create(
            user_id,
            biz_id,
            {
                "name": "Chocolate Cake",
                "category": "Bakery / Café",
                "price": 500,
                "description": "Fresh 500g eggless chocolate truffle cake.",
                "target_audience": "Families & celebrations",
            },
        )
        ProductModel.create(
            user_id,
            biz_id,
            {
                "name": "Artisanal Iced Caramel Latte",
                "category": "Bakery / Café",
                "price": 180,
                "description": "Slow-brewed cold coffee topped with fresh cream.",
                "target_audience": "Young adults & office neighbors",
            },
        )

    if not ContentModel.list_by_user(user_id):
        ContentModel.create(
            user_id,
            biz_id,
            {
                "product_name": "Chocolate Cake",
                "platform": "WhatsApp / Instagram / Facebook",
                "content_type": "Advertisement",
                "objective": "10% discount",
                "language": "English",
                "tone": "Friendly",
                "headline": "Make Your Celebrations Sweeter with Chocolate Cake!",
                "caption": "Make your celebrations sweeter! Get our delicious Chocolate Cake at just ₹450 (instead of ₹500 — 10% off). Order today on 98765 43210!",
                "promotional_description": "Fresh 500g eggless chocolate truffle cake baked daily at Lakshmi Home Bakery.",
                "ad_copy": "Instagram & Facebook ready",
                "hashtags": "#LakshmiBakery #ChocolateCake #BengaluruLocal #SupportLocal",
                "cta": "Order today!",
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
                "channels": "WhatsApp Status & Instagram",
                "strategy": "Post a bright cake photo on Friday evening with 10% weekend off.",
                "promotional_ideas": "Families love weekend treats.",
                "budget": 500,
                "duration_days": 3,
                "expected_kpis": "More weekend orders",
                "status": "Active",
                "data_source": "Sample Data",
            },
        )

    if not SegmentModel.list_by_user(user_id):
        SegmentModel.replace_ai_segments(user_id, biz_id, demo_customer_segments(biz, ProductModel.list_by_user(user_id)))

    if not OfferModel.list_by_user(user_id):
        OfferModel.create(
            user_id,
            biz_id,
            {
                "product_name": "Chocolate Cake",
                "offer_type": "Weekend Special",
                "offer_title": "Weekend Treat: Chocolate Cake at ₹450",
                "discount_value": "10% Off (Now ₹450)",
                "description": "Celebrate the weekend with fresh Chocolate Cake at ₹450.",
                "target_audience": "Weekend Families",
                "validity_period": "This Saturday & Sunday",
                "marketing_objective": "Boost weekend orders",
                "recommendation_reason": "Attracts families without discounting weekday prices.",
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

    session["user_id"] = user_id
    session["user_name"] = "Lakshmi Devi (Demo Shop)"
    flash("Signed in to Demo Shop (Lakshmi Home Bakery)! All features are ready to demonstrate.", "success")
    return redirect(url_for("pages.dashboard"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("pages.landing"))
