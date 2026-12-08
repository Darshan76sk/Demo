import io
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from app import app
from database import execute_write, query_one


def run_tests():
    client_a = app.test_client()
    client_b = app.test_client()

    # 1. Landing & Auth Guard
    assert client_a.get("/").status_code == 200
    assert client_a.get("/dashboard").status_code == 302
    assert client_a.get("/api/products").status_code == 401

    execute_write("DELETE FROM users WHERE email IN (%s, %s)", ("shop_a@example.com", "shop_b@example.com"))

    # 2. Register Shopkeeper A & verify password hash
    reg = client_a.post(
        "/register",
        data={
            "full_name": "Lakshmi Devi",
            "email": "shop_a@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=False,
    )
    assert reg.status_code == 302
    user_a = query_one("SELECT * FROM users WHERE email = %s", ("shop_a@example.com",))
    assert user_a and user_a["password_hash"] != "password123"

    # 3. Language switching (English -> Kannada -> Hindi -> English)
    for lang, expected_nav in [
        ("Kannada", "ನನ್ನ ವ್ಯಾಪಾರ".encode("utf-8")),
        ("Hindi", "मेरा व्यापार".encode("utf-8")),
        ("English", b"My Business"),
    ]:
        lr = client_a.post("/api/language", json={"language": lang})
        assert lr.status_code == 200
        dash = client_a.get("/dashboard")
        assert dash.status_code == 200 and expected_nav in dash.data

    # 4. Simple 4-field Business Profile
    bp = client_a.post(
        "/api/business-profile",
        data={
            "business_name": "Lakshmi Bakery",
            "business_category": "Bakery / Café",
            "location": "MG Road, Bengaluru",
            "contact_phone": "98765 43210",
        },
    )
    assert bp.status_code == 200 and bp.get_json()["business"]["business_name"] == "Lakshmi Bakery"

    # 5. Simple Product with optional image upload + isolation check
    pr = client_a.post(
        "/api/products",
        data={
            "name": "Chocolate Cake",
            "price": "500",
            "description": "Fresh eggless 500g cake",
            "image": (io.BytesIO(b"<svg xmlns='http://www.w3.org/2000/svg'></svg>"), "cake.svg"),
        },
        content_type="multipart/form-data",
    )
    assert pr.status_code == 201
    prod = pr.get_json()["products"][0]
    assert prod["image_path"].startswith("/static/images/uploads/")

    client_b.post(
        "/register",
        data={
            "full_name": "Shop B",
            "email": "shop_b@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    assert len(client_b.get("/api/products").get_json()["products"]) == 0

    # 6. Verify all pages return 200
    for path in ["/dashboard", "/business-profile", "/products", "/content-generator", "/campaigns", "/segmentation", "/offers", "/analytics"]:
        assert client_a.get(path).status_code == 200, f"{path} failed"

    # 7. All 5 AI modules work smoothly in Demo Mode (and cleanly report engine mode)
    ad_res = client_a.post("/api/content/generate", json={"product_name": "Chocolate Cake", "product_price": 500, "offer_text": "10% discount"})
    assert ad_res.status_code == 200
    ad_json = ad_res.get_json()
    assert ad_json["engine"] in ("gemini", "demo-assistant")
    assert "450" in ad_json["ad"]["whatsapp_message"]

    # Multilingual AI generation check (Kannada & Hindi)
    ad_kn = client_a.post("/api/content/generate", json={"product_name": "Chocolate Cake", "product_price": 500, "offer_text": "10% discount", "language": "Kannada"})
    assert ad_kn.status_code == 200 and "450" in ad_kn.get_json()["ad"]["whatsapp_message"]

    ideas_res = client_a.post("/api/ideas/generate", json={"goal": "Get more customers"})
    assert ideas_res.status_code == 200 and len(ideas_res.get_json()["ideas"]) == 4

    offers_res = client_a.post("/api/offers/generate", json={"product_name": "Chocolate Cake", "product_price": 500})
    assert offers_res.status_code == 200 and len(offers_res.get_json()["offers"]) == 5

    seg_res = client_a.post("/api/segmentation/generate", json={})
    assert seg_res.status_code == 200 and len(seg_res.get_json()["segments"]) == 4

    # 8. Simple Results, plain-English comparison, and AI tips
    client_a.post("/api/analytics/performance", json={"campaign_name": "Weekday Post", "platform": "Instagram", "reach": 200, "clicks": 10, "conversions": 3})
    r2 = client_a.post("/api/analytics/performance", json={"campaign_name": "Weekend Offer", "platform": "WhatsApp", "reach": 450, "clicks": 35, "conversions": 12})
    assert r2.status_code == 201
    summary = r2.get_json()["analytics"]["simple_insight"]
    assert "Weekend Offer" in summary and "more customer responses" in summary

    tips_res = client_a.post("/api/recommendations/analyze", json={})
    assert tips_res.status_code == 200

    # 9. One-click Demo Login works end-to-end
    demo_client = app.test_client()
    dl = demo_client.post("/demo-login", follow_redirects=False)
    assert dl.status_code == 302 and "/dashboard" in dl.headers["Location"]
    assert demo_client.get("/dashboard").status_code == 200

    # Cleanup
    execute_write("DELETE FROM users WHERE email IN (%s, %s)", ("shop_a@example.com", "shop_b@example.com"))
    img_full = os.path.join(os.path.dirname(__file__), prod["image_path"].lstrip("/"))
    if os.path.exists(img_full):
        os.remove(img_full)
    print("SIMPLIFIED_MARKETMATE_TESTS_PASSED")


if __name__ == "__main__":
    run_tests()
