from typing import Any, Dict, List, Tuple

import pandas as pd
from rapidfuzz import fuzz


def normalize_text(value: Any) -> str:
    return str(value).strip().lower()


def score_catalog_match(extracted: Dict[str, Any], row: pd.Series) -> Tuple[float, List[str]]:
    score = 0.0
    reasons = []

    product_type = normalize_text(extracted.get("product_type", ""))
    material = normalize_text(extracted.get("material", ""))
    size_inches = normalize_text(extracted.get("size_inches", ""))
    pressure_rating = normalize_text(extracted.get("pressure_rating", ""))
    brand_or_series = normalize_text(extracted.get("brand_or_series", ""))
    industry = normalize_text(extracted.get("industry", ""))

    row_name = normalize_text(row.get("name", ""))
    row_category = normalize_text(row.get("category", ""))
    row_material = normalize_text(row.get("material", ""))
    row_size = normalize_text(row.get("size_inches", ""))
    row_pressure = normalize_text(row.get("pressure_rating", ""))
    row_industry = normalize_text(row.get("industry", ""))
    row_desc = normalize_text(row.get("description", ""))

    if product_type:
        if product_type == row_category:
            score += 25
            reasons.append(f"Matched product type: {product_type}")
        elif fuzz.partial_ratio(product_type, row_category) > 75:
            score += 12
            reasons.append(f"Partial product type match: {product_type}")

    if material:
        if material == row_material:
            score += 20
            reasons.append(f"Matched material: {material}")
        elif fuzz.partial_ratio(material, row_material) > 75:
            score += 10
            reasons.append(f"Partial material match: {material}")

    if size_inches:
        if size_inches == row_size:
            score += 18
            reasons.append(f"Matched size: {size_inches} inch")
        elif fuzz.partial_ratio(size_inches, row_size) > 80:
            score += 9
            reasons.append(f"Partial size match: {size_inches}")

    if pressure_rating and pressure_rating == row_pressure:
        score += 12
        reasons.append(f"Matched pressure rating: {pressure_rating}")

    if industry:
        if industry == row_industry:
            score += 10
            reasons.append(f"Matched industry: {industry}")
        elif fuzz.partial_ratio(industry, row_industry) > 75:
            score += 5
            reasons.append(f"Partial industry match: {industry}")

    if brand_or_series:
        combined = f"{row_name} {row_desc}"
        if fuzz.partial_ratio(brand_or_series, combined) > 75:
            score += 10
            reasons.append(f"Matched brand/series mention: {brand_or_series}")

    query_blob = " ".join(
        [
            product_type,
            material,
            size_inches,
            pressure_rating,
            brand_or_series,
            industry,
        ]
    ).strip()

    if query_blob:
        combined = (
            f"{row_name} {row_category} {row_material} {row_size} "
            f"{row_pressure} {row_industry} {row_desc}"
        )
        score += min(5, fuzz.token_set_ratio(query_blob, combined) / 20)

    return round(min(score, 100), 2), reasons


def confidence_label(score: float, missing_fields_count: int) -> str:
    adjusted = score - (missing_fields_count * 4)

    if adjusted >= 75:
        return "Auto-approve"

    if adjusted >= 50:
        return "Needs human review"

    return "Ask customer follow-up"
