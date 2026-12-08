from database import execute_write, query_all, query_one


class UserModel:
    @staticmethod
    def get_by_email(email):
        return query_one("SELECT * FROM users WHERE email = %s", (email.strip().lower(),))

    @staticmethod
    def get_by_id(user_id):
        return query_one(
            "SELECT id, full_name, email, email_notifications, weekly_digest, default_language, created_at "
            "FROM users WHERE id = %s",
            (user_id,),
        )

    @staticmethod
    def get_auth_by_id(user_id):
        return query_one("SELECT * FROM users WHERE id = %s", (user_id,))

    @staticmethod
    def create(full_name, email, password_hash):
        return execute_write(
            "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)",
            (full_name.strip(), email.strip().lower(), password_hash),
        )

    @staticmethod
    def update_settings(user_id, full_name, email_notifications, weekly_digest, default_language):
        execute_write(
            """
            UPDATE users
            SET full_name = %s, email_notifications = %s, weekly_digest = %s, default_language = %s
            WHERE id = %s
            """,
            (full_name.strip(), int(email_notifications), int(weekly_digest), default_language, user_id),
        )

    @staticmethod
    def update_password(user_id, password_hash):
        execute_write("UPDATE users SET password_hash = %s WHERE id = %s", (password_hash, user_id))


class BusinessModel:
    @staticmethod
    def get_by_user(user_id):
        return query_one("SELECT * FROM business_profiles WHERE user_id = %s", (user_id,))

    @staticmethod
    def upsert(user_id, data):
        existing = BusinessModel.get_by_user(user_id)
        if existing:
            execute_write(
                """
                UPDATE business_profiles
                SET business_name = %s, business_category = %s, business_description = %s,
                    location = %s, contact_email = %s, contact_phone = %s, website_url = %s,
                    target_audience = %s, instagram_url = %s, facebook_url = %s,
                    whatsapp_number = %s, linkedin_url = %s, logo_path = %s, monthly_budget = %s
                WHERE user_id = %s
                """,
                (
                    data["business_name"],
                    data["business_category"],
                    data["business_description"],
                    data["location"],
                    data.get("contact_email", ""),
                    data.get("contact_phone", ""),
                    data.get("website_url", ""),
                    data["target_audience"],
                    data.get("instagram_url", ""),
                    data.get("facebook_url", ""),
                    data.get("whatsapp_number", ""),
                    data.get("linkedin_url", ""),
                    data.get("logo_path") or existing.get("logo_path", ""),
                    float(data.get("monthly_budget") or 5000),
                    user_id,
                ),
            )
            return existing["id"]

        return execute_write(
            """
            INSERT INTO business_profiles (
                user_id, business_name, business_category, business_description,
                location, contact_email, contact_phone, website_url, target_audience,
                instagram_url, facebook_url, whatsapp_number, linkedin_url, logo_path, monthly_budget
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                data["business_name"],
                data["business_category"],
                data["business_description"],
                data["location"],
                data.get("contact_email", ""),
                data.get("contact_phone", ""),
                data.get("website_url", ""),
                data["target_audience"],
                data.get("instagram_url", ""),
                data.get("facebook_url", ""),
                data.get("whatsapp_number", ""),
                data.get("linkedin_url", ""),
                data.get("logo_path", ""),
                float(data.get("monthly_budget") or 5000),
            ),
        )


class ProductModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM products WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def get_by_id(product_id, user_id):
        return query_one("SELECT * FROM products WHERE id = %s AND user_id = %s", (product_id, user_id))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO products (user_id, business_id, name, category, price, description, target_audience, image_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["name"],
                data.get("category") or "General",
                float(data["price"]),
                data["description"],
                data.get("target_audience") or "Local customers",
                data.get("image_path") or "",
            ),
        )

    @staticmethod
    def update(product_id, user_id, data):
        existing = ProductModel.get_by_id(product_id, user_id)
        img = data.get("image_path") or (existing.get("image_path", "") if existing else "")
        execute_write(
            """
            UPDATE products
            SET name = %s, category = %s, price = %s, description = %s, target_audience = %s, image_path = %s
            WHERE id = %s AND user_id = %s
            """,
            (
                data["name"],
                data.get("category") or "General",
                float(data["price"]),
                data["description"],
                data.get("target_audience") or "Local customers",
                img,
                product_id,
                user_id,
            ),
        )

    @staticmethod
    def delete(product_id, user_id):
        execute_write("DELETE FROM products WHERE id = %s AND user_id = %s", (product_id, user_id))


class ContentModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM generated_content WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO generated_content (
                user_id, business_id, product_name, platform, content_type, objective,
                language, tone, headline, caption, promotional_description, ad_copy,
                hashtags, cta, festival_angle, source_model
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["product_name"],
                data["platform"],
                data["content_type"],
                data["objective"],
                data.get("language", "English"),
                data["tone"],
                data["headline"],
                data["caption"],
                data["promotional_description"],
                data["ad_copy"],
                data["hashtags"],
                data["cta"],
                data.get("festival_angle", ""),
                data.get("source_model", "gemini-2.5-flash"),
            ),
        )

    @staticmethod
    def update(content_id, user_id, data):
        execute_write(
            """
            UPDATE generated_content
            SET headline = %s, caption = %s, promotional_description = %s, ad_copy = %s, hashtags = %s, cta = %s
            WHERE id = %s AND user_id = %s
            """,
            (
                data["headline"],
                data["caption"],
                data["promotional_description"],
                data["ad_copy"],
                data["hashtags"],
                data["cta"],
                content_id,
                user_id,
            ),
        )

    @staticmethod
    def delete(content_id, user_id):
        execute_write("DELETE FROM generated_content WHERE id = %s AND user_id = %s", (content_id, user_id))


class CampaignModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM marketing_campaigns WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO marketing_campaigns (
                user_id, business_id, campaign_name, product_name, product_price,
                objective, target_audience, channels, strategy, promotional_ideas,
                budget, duration_days, expected_kpis, status, data_source
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["campaign_name"],
                data["product_name"],
                float(data.get("product_price") or 0),
                data["objective"],
                data["target_audience"],
                data["channels"],
                data["strategy"],
                data["promotional_ideas"],
                float(data.get("budget") or 0),
                int(data.get("duration_days") or 14),
                data["expected_kpis"],
                data.get("status", "Planned"),
                data.get("data_source", "AI Assisted"),
            ),
        )

    @staticmethod
    def update(campaign_id, user_id, data):
        execute_write(
            """
            UPDATE marketing_campaigns
            SET campaign_name = %s, objective = %s, target_audience = %s, channels = %s,
                strategy = %s, promotional_ideas = %s, budget = %s, duration_days = %s,
                expected_kpis = %s, status = %s
            WHERE id = %s AND user_id = %s
            """,
            (
                data["campaign_name"],
                data["objective"],
                data["target_audience"],
                data["channels"],
                data["strategy"],
                data["promotional_ideas"],
                float(data.get("budget") or 0),
                int(data.get("duration_days") or 14),
                data["expected_kpis"],
                data.get("status", "Planned"),
                campaign_id,
                user_id,
            ),
        )

    @staticmethod
    def delete(campaign_id, user_id):
        execute_write("DELETE FROM marketing_campaigns WHERE id = %s AND user_id = %s", (campaign_id, user_id))


class SegmentModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM customer_segments WHERE user_id = %s ORDER BY estimated_share DESC, id DESC", (user_id,))

    @staticmethod
    def replace_ai_segments(user_id, business_id, segments):
        execute_write(
            "DELETE FROM customer_segments WHERE user_id = %s AND source_type = 'AI Generated'",
            (user_id,),
        )
        for seg in segments:
            execute_write(
                """
                INSERT INTO customer_segments (
                    user_id, business_id, segment_name, segment_type, interests,
                    buying_behaviour, customer_needs, recommended_channels, marketing_strategy,
                    estimated_share, source_type
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'AI Generated')
                """,
                (
                    user_id,
                    business_id,
                    seg["segment_name"],
                    seg["segment_type"],
                    seg["interests"],
                    seg["buying_behaviour"],
                    seg["customer_needs"],
                    seg["recommended_channels"],
                    seg["marketing_strategy"],
                    int(seg.get("estimated_share") or 25),
                ),
            )


class CustomerRecordModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM customer_records WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO customer_records (
                user_id, business_id, customer_label, age_group, occupation_group,
                location_area, avg_spend, purchase_frequency, preferred_channel, interests, data_origin
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["customer_label"],
                data["age_group"],
                data["occupation_group"],
                data.get("location_area", ""),
                float(data.get("avg_spend") or 0),
                data.get("purchase_frequency", "Monthly"),
                data.get("preferred_channel", "Instagram"),
                data.get("interests", ""),
                data.get("data_origin", "Manual Entry"),
            ),
        )

    @staticmethod
    def delete(record_id, user_id):
        execute_write("DELETE FROM customer_records WHERE id = %s AND user_id = %s", (record_id, user_id))


class OfferModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM promotional_offers WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO promotional_offers (
                user_id, business_id, product_name, offer_type, offer_title,
                discount_value, description, target_audience, validity_period,
                marketing_objective, recommendation_reason
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["product_name"],
                data["offer_type"],
                data["offer_title"],
                data["discount_value"],
                data["description"],
                data["target_audience"],
                data["validity_period"],
                data["marketing_objective"],
                data["recommendation_reason"],
            ),
        )

    @staticmethod
    def delete(offer_id, user_id):
        execute_write("DELETE FROM promotional_offers WHERE id = %s AND user_id = %s", (offer_id, user_id))


class PerformanceModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM campaign_performance WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO campaign_performance (
                user_id, business_id, campaign_id, campaign_name, report_month, platform,
                reach, impressions, clicks, leads, conversions, spend, revenue, data_label
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data.get("campaign_id"),
                data["campaign_name"],
                data["report_month"],
                data["platform"],
                int(data.get("reach") or 0),
                int(data.get("impressions") or 0),
                int(data.get("clicks") or 0),
                int(data.get("leads") or 0),
                int(data.get("conversions") or 0),
                float(data.get("spend") or 0),
                float(data.get("revenue") or 0),
                data.get("data_label", "Manual Entry"),
            ),
        )

    @staticmethod
    def delete(perf_id, user_id):
        execute_write("DELETE FROM campaign_performance WHERE id = %s AND user_id = %s", (perf_id, user_id))


class RecommendationModel:
    @staticmethod
    def list_by_user(user_id):
        return query_all("SELECT * FROM ai_recommendations WHERE user_id = %s ORDER BY id DESC", (user_id,))

    @staticmethod
    def create(user_id, business_id, data):
        return execute_write(
            """
            INSERT INTO ai_recommendations (
                user_id, business_id, performance_summary, successful_campaigns, poor_campaigns,
                identified_issues, audience_recommendations, content_recommendations,
                platform_recommendations, budget_adjustments, strategy_improvements,
                future_opportunities, analyzed_campaigns_count
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                business_id,
                data["performance_summary"],
                data["successful_campaigns"],
                data["poor_campaigns"],
                data["identified_issues"],
                data["audience_recommendations"],
                data["content_recommendations"],
                data["platform_recommendations"],
                data["budget_adjustments"],
                data["strategy_improvements"],
                data["future_opportunities"],
                int(data.get("analyzed_campaigns_count") or 0),
            ),
        )


class NotificationModel:
    @staticmethod
    def list_by_user(user_id, limit=15):
        return query_all(
            "SELECT * FROM notifications WHERE user_id = %s ORDER BY id DESC LIMIT %s",
            (user_id, limit),
        )

    @staticmethod
    def create(user_id, title, message, category="info"):
        return execute_write(
            "INSERT INTO notifications (user_id, title, message, category) VALUES (%s, %s, %s, %s)",
            (user_id, title, message, category),
        )

    @staticmethod
    def mark_all_read(user_id):
        execute_write("UPDATE notifications SET is_read = 1 WHERE user_id = %s", (user_id,))
