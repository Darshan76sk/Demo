from collections import defaultdict


def compute_analytics(campaigns, performance_rows, contents=None, offers=None):
    """Calculate simple, accurate shop results strictly from stored rows."""
    contents = contents or []
    offers = offers or []

    total_ads = len(contents)
    total_campaigns = len(campaigns)
    active_offers = len(offers)
    active_campaigns = sum(1 for c in campaigns if (c.get("status") or "").lower() == "active")
    completed_campaigns = sum(1 for c in campaigns if (c.get("status") or "").lower() == "completed")
    planned_budget = round(sum(float(c.get("budget") or 0) for c in campaigns), 2)

    total_reach = sum(int(r.get("reach") or 0) for r in performance_rows)
    total_impressions = sum(int(r.get("impressions") or 0) for r in performance_rows)
    total_clicks = sum(int(r.get("clicks") or 0) for r in performance_rows)
    total_leads = sum(int(r.get("leads") or 0) for r in performance_rows)
    total_conversions = sum(int(r.get("conversions") or 0) for r in performance_rows)
    total_spend = round(sum(float(r.get("spend") or 0) for r in performance_rows), 2)
    total_revenue = round(sum(float(r.get("revenue") or 0) for r in performance_rows), 2)

    ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions > 0 else 0.0
    conversion_rate = round((total_conversions / total_clicks) * 100, 2) if total_clicks > 0 else 0.0

    by_campaign = defaultdict(lambda: {"reach": 0, "responses": 0, "sales": 0})
    for r in performance_rows:
        name = r.get("campaign_name") or "Promotion"
        by_campaign[name]["reach"] += int(r.get("reach") or 0)
        by_campaign[name]["responses"] += int(r.get("clicks") or 0)
        by_campaign[name]["sales"] += int(r.get("conversions") or 0)

    camp_labels = list(by_campaign.keys())

    # Plain-English factual comparison sentence
    simple_insight = "Add your shop's campaign or offer results below to see an easy comparison here."
    if len(performance_rows) == 1:
        only = performance_rows[0]
        simple_insight = (
            f"So far, '{only['campaign_name']}' reached {only['reach']} people "
            f"and brought {only['clicks']} customer responses."
        )
    elif len(by_campaign) >= 2:
        ranked = sorted(by_campaign.items(), key=lambda kv: kv[1]["responses"], reverse=True)
        top_name, top_vals = ranked[0]
        prev_name, prev_vals = ranked[1]
        if top_vals["responses"] > prev_vals["responses"]:
            simple_insight = (
                f"'{top_name}' received more customer responses ({top_vals['responses']}) "
                f"than '{prev_name}' ({prev_vals['responses']})."
            )
        else:
            simple_insight = (
                f"'{top_name}' and '{prev_name}' both received {top_vals['responses']} customer responses."
            )

    sample_count = sum(1 for r in performance_rows if "sample" in (r.get("data_label") or "").lower())
    manual_count = len(performance_rows) - sample_count

    return {
        "kpis": {
            "total_ads": total_ads,
            "total_campaigns": total_campaigns,
            "active_offers": active_offers,
            "active_campaigns": active_campaigns,
            "completed_campaigns": completed_campaigns,
            "marketing_budget": planned_budget,
            "total_reach": total_reach,
            "impressions": total_impressions,
            "clicks": total_clicks,
            "leads": total_leads,
            "conversions": total_conversions,
            "ctr": ctr,
            "conversion_rate": conversion_rate,
            "total_spend": total_spend,
            "total_revenue": total_revenue,
            "sample_rows": sample_count,
            "manual_rows": manual_count,
        },
        "simple_insight": simple_insight,
        "charts": {
            "campaigns": {
                "labels": camp_labels,
                "reach": [by_campaign[c]["reach"] for c in camp_labels],
                "responses": [by_campaign[c]["responses"] for c in camp_labels],
                "sales": [by_campaign[c]["sales"] for c in camp_labels],
            },
        },
    }


def summarize_customer_records(records):
    if not records:
        return {"count": 0, "avg_spend": 0.0, "by_occupation": {}, "by_channel": {}, "by_age": {}}
    occ = defaultdict(int)
    chan = defaultdict(int)
    age = defaultdict(int)
    total_spend = 0.0
    for r in records:
        occ[r.get("occupation_group") or "Local customers"] += 1
        chan[r.get("preferred_channel") or "WhatsApp"] += 1
        age[r.get("age_group") or "Adult"] += 1
        total_spend += float(r.get("avg_spend") or 0)
    return {
        "count": len(records),
        "avg_spend": round(total_spend / len(records), 2),
        "by_occupation": dict(occ),
        "by_channel": dict(chan),
        "by_age": dict(age),
    }
