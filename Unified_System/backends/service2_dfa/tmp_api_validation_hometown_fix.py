import json
import time
import urllib.request
from collections import Counter
from pathlib import Path


def post(url, payload, timeout=240):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


ok = False
report = {
    "health_status": "unknown",
    "search_id": None,
    "profile_id": None,
    "pii_count": 0,
    "noisy_location_items": 0,
    "noisy_category_items": 0,
    "placeholder_education_items": 0,
    "quote_workplace_items": 0,
    "pii_types": {},
    "error": None,
}

report_path = Path(__file__).with_name("tmp_api_validation_hometown_fix_result.json")

for _ in range(40):
    try:
        with urllib.request.urlopen("http://localhost:8000/api/health", timeout=4) as response:
            health = json.loads(response.read().decode("utf-8", "replace"))
            if health.get("status"):
                print("HEALTH_STATUS=" + str(health.get("status")))
                report["health_status"] = str(health.get("status"))
                ok = True
                break
    except Exception:
        pass
    time.sleep(2)

if not ok:
    print("HEALTH_STATUS=unreachable")
    report["health_status"] = "unreachable"
    report["error"] = "backend_unreachable"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    raise SystemExit(2)

search_payload = {
    "identifier": "Tharushi Amunugama",
    "platforms": ["facebook"],
    "max_results_per_platform": 1,
}
search = post("http://localhost:8000/api/platform-search", search_payload, timeout=240)
print("SEARCH_ID=" + str(search.get("search_id")))
report["search_id"] = search.get("search_id")

facebook_results = (search.get("platform_results", {}).get("facebook") or [])
if not facebook_results:
    print("NO_FACEBOOK_RESULTS=1")
    report["error"] = "no_facebook_results"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    raise SystemExit(3)

profile_id = facebook_results[0].get("profile_id")
print("PROFILE_ID=" + str(profile_id))
report["profile_id"] = profile_id

analysis_payload = {
    "search_id": search.get("search_id"),
    "selected_profile_ids": [profile_id],
    "identifier": search.get("identifier"),
    "platform_results": search.get("platform_results"),
    "analysis_options": {
        "scrape_posts": False,
        "max_posts": 0,
        "detect_impersonations": True,
        "extract_pii": True,
        "generate_report": False,
    },
}
analysis = post(
    "http://localhost:8000/api/analyze-selected-profiles",
    analysis_payload,
    timeout=480,
)

pii_items = analysis.get("exposed_pii") or []
print("PII_COUNT=" + str(len(pii_items)))
report["pii_count"] = len(pii_items)

noise_tokens = [
    "a device or location",
    "mark as read",
    "unread",
    "welcome to",
    "approved a login",
    "notifications",
    "find friends",
    "go to feed",
    "visit help centre",
]

noisy_location_items = [
    item for item in pii_items
    if str(item.get("type", "")) in ("hometown", "location")
    and any(token in str(item.get("value", "")).lower() for token in noise_tokens)
]
print("NOISY_LOCATION_ITEMS=" + str(len(noisy_location_items)))
report["noisy_location_items"] = len(noisy_location_items)

noisy_category_items = [
    item for item in pii_items
    if str(item.get("type", "")) in ("hometown", "location", "education", "workplace", "organization", "relationship_status")
    and any(token in str(item.get("value", "")).lower() for token in noise_tokens)
]
print("NOISY_CATEGORY_ITEMS=" + str(len(noisy_category_items)))
report["noisy_category_items"] = len(noisy_category_items)

placeholder_education_items = [
    item for item in pii_items
    if str(item.get("type", "")).lower() == "education"
    and str(item.get("value", "")).strip().lower() in {"more", "all", "overview", "education"}
]
print("PLACEHOLDER_EDUCATION_ITEMS=" + str(len(placeholder_education_items)))
report["placeholder_education_items"] = len(placeholder_education_items)

quote_workplace_items = [
    item for item in pii_items
    if str(item.get("type", "")).lower() in {"workplace", "organization"}
    and "..." in str(item.get("value", ""))
]
print("QUOTE_WORKPLACE_ITEMS=" + str(len(quote_workplace_items)))
report["quote_workplace_items"] = len(quote_workplace_items)

counts = Counter(str(item.get("type", "unknown")) for item in pii_items)
print("PII_TYPES=" + ",".join(f"{k}:{v}" for k, v in sorted(counts.items())))
report["pii_types"] = dict(sorted(counts.items()))

report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
