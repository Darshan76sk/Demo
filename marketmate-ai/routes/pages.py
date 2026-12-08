import json
from flask import Blueprint, redirect, render_template, session, url_for
from database import get_db_status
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
from services.gemini_service import is_gemini_configured
from services.i18n import get_translations

pages_bp = Blueprint("pages", __name__)


def _common_context(active_page):
    user_id = session["user_id"]
    user = UserModel.get_by_id(user_id)
    business = BusinessModel.get_by_user(user_id)
    lang = session.get("language") or (user.get("default_language") if user else "English") or "English"
    notifications = NotificationModel.list_by_user(user_id, limit=6)
    unread_count = sum(1 for n in notifications if not n["is_read"])
    return {
        "active_page": active_page,
        "current_user": user,
        "business": business,
        "lang": lang,
        "t": get_translations(lang),
        "notifications": notifications,
        "unread_count": unread_count,
        "gemini_configured": is_gemini_configured(),
        "db_status": get_db_status(),
    }


@pages_bp.route("/")
def landing():
    return render_template("landing.html", logged_in=bool(session.get("user_id")))


@pages_bp.route("/dashboard")
@login_required
def dashboard():
    ctx = _common_context("dashboard")
    user_id = session["user_id"]
    products = ProductModel.list_by_user(user_id)
    campaigns = CampaignModel.list_by_user(user_id)
    contents = ContentModel.list_by_user(user_id)
    offers = OfferModel.list_by_user(user_id)
    perf = PerformanceModel.list_by_user(user_id)
    analytics = compute_analytics(campaigns, perf, contents=contents, offers=offers)
    return render_template(
        "dashboard.html",
        **ctx,
        products=products,
        campaigns=campaigns,
        contents=contents,
        offers=offers,
        analytics=analytics,
    )


@pages_bp.route("/business-profile")
@login_required
def business_profile():
    ctx = _common_context("business_profile")
    return render_template("business_profile.html", **ctx)


@pages_bp.route("/products")
@login_required
def products():
    ctx = _common_context("products")
    items = ProductModel.list_by_user(session["user_id"])
    return render_template("products.html", **ctx, products=items)


@pages_bp.route("/content-generator")
@login_required
def content_generator():
    ctx = _common_context("content_generator")
    user_id = session["user_id"]
    return render_template(
        "content_generator.html",
        **ctx,
        products=ProductModel.list_by_user(user_id),
        saved_contents=ContentModel.list_by_user(user_id),
    )


@pages_bp.route("/campaigns")
@login_required
def campaigns():
    ctx = _common_context("campaigns")
    user_id = session["user_id"]
    return render_template(
        "campaigns.html",
        **ctx,
        products=ProductModel.list_by_user(user_id),
        campaigns=CampaignModel.list_by_user(user_id),
    )


@pages_bp.route("/segmentation")
@login_required
def segmentation():
    ctx = _common_context("segmentation")
    user_id = session["user_id"]
    ai_segments = SegmentModel.list_by_user(user_id)
    records = CustomerRecordModel.list_by_user(user_id)
    return render_template(
        "segmentation.html",
        **ctx,
        ai_segments=ai_segments,
        customer_records=records,
        record_summary=summarize_customer_records(records),
    )


@pages_bp.route("/offers")
@login_required
def offers():
    ctx = _common_context("offers")
    user_id = session["user_id"]
    return render_template(
        "offers.html",
        **ctx,
        products=ProductModel.list_by_user(user_id),
        offers=OfferModel.list_by_user(user_id),
    )


@pages_bp.route("/analytics")
@login_required
def analytics():
    ctx = _common_context("analytics")
    user_id = session["user_id"]
    campaigns = CampaignModel.list_by_user(user_id)
    contents = ContentModel.list_by_user(user_id)
    offers = OfferModel.list_by_user(user_id)
    perf = PerformanceModel.list_by_user(user_id)
    history = RecommendationModel.list_by_user(user_id)

    latest_tips = []
    latest_summary = ""
    if history:
        latest_summary = history[0].get("performance_summary", "")
        try:
            latest_tips = json.loads(history[0].get("successful_campaigns") or "[]")
        except Exception:
            latest_tips = []

    summary = compute_analytics(campaigns, perf, contents=contents, offers=offers)
    return render_template(
        "analytics.html",
        **ctx,
        campaigns=campaigns,
        performance_rows=perf,
        analytics=summary,
        latest_summary=latest_summary,
        latest_tips=latest_tips,
    )


@pages_bp.route("/recommendations")
@login_required
def recommendations():
    return redirect(url_for("pages.analytics"))


@pages_bp.route("/settings")
@login_required
def settings():
    ctx = _common_context("settings")
    return render_template("settings.html", **ctx)
