"""
Recommendation Engine for Smart Canteen System.
Implements bounded Knapsack / Backtracking combination search with:
- Exact Budget Matching (Exact Budget Challenge)
- Multi-factor scoring (Preference alignment, Portion per person, Meal variety, Budget efficiency)
- Curated combo recommendations (Exact Match, Most Filling, Best Value, Snack Attack, Healthy Choice).
"""

from itertools import combinations_with_replacement
from typing import List, Dict, Any

def get_recommendations(items: List[Dict[str, Any]], budget: float, preference: str = "all", persons: int = 1) -> Dict[str, Any]:
    """
    Finds and ranks optimal food item combinations based on budget, taste preference, and person count.
    
    Args:
        items: List of available food item dictionaries from the database.
        budget: Customer's entered budget (e.g. 50, 100).
        preference: Dietary/Taste preference ('all', 'Spicy', 'Filling', 'Healthy', 'Light', 'Sweet', 'Beverage').
        persons: Number of people sharing the order (default 1).
    
    Returns:
        Structured dictionary containing exact matches, best combos, and classified recommendation cards.
    """
    if budget <= 0 or not items:
        return {
            "budget": budget,
            "preference": preference,
            "persons": persons,
            "exact_matches": [],
            "is_exact_available": False,
            "savings": 0,
            "combos": {
                "exact_challenge": None,
                "most_filling": None,
                "best_value": None,
                "snack_attack": None,
                "preference_special": None
            },
            "all_ranked_combos": []
        }

    # Filter out items that exceed the whole budget by themselves
    valid_items = [item for item in items if item["price"] <= budget and item.get("is_available", 1) == 1 and item.get("stock", 1) > 0]
    
    if not valid_items:
        return {
            "budget": budget,
            "preference": preference,
            "persons": persons,
            "exact_matches": [],
            "is_exact_available": False,
            "savings": budget,
            "combos": {
                "exact_challenge": None,
                "most_filling": None,
                "best_value": None,
                "snack_attack": None,
                "preference_special": None
            },
            "all_ranked_combos": []
        }

    # Generate candidate combinations using bounded search
    # For 1 person, combo size typically 1 to 4 items. For P persons, up to max(4, P * 2) items.
    max_items_in_combo = min(6, max(3, persons * 2))
    
    raw_combos = []
    seen_combos = set()

    # Search through combinations of length 1 up to max_items_in_combo
    for r in range(1, max_items_in_combo + 1):
        for combo in combinations_with_replacement(valid_items, r):
            total_price = sum(it["price"] for it in combo)
            if total_price <= budget:
                # Create a canonical key to avoid duplicate item sets
                # e.g., tuple of sorted (item_id, qty)
                counts = {}
                for it in combo:
                    counts[it["id"]] = counts.get(it["id"], 0) + 1
                
                # Check if quantities exceed current stock
                valid_stock = True
                for it in combo:
                    if counts[it["id"]] > it.get("stock", 99):
                        valid_stock = False
                        break
                if not valid_stock:
                    continue

                canonical_key = tuple(sorted(counts.items()))
                if canonical_key not in seen_combos:
                    seen_combos.add(canonical_key)
                    raw_combos.append(combo)

    # Process each raw combo into structured format with metrics & scoring
    processed_combos = []
    for combo in raw_combos:
        item_map = {}
        total_price = 0
        total_calories = 0
        categories_set = set()
        preferences_set = set()
        total_items_count = len(combo)

        for it in combo:
            total_price += it["price"]
            total_calories += it.get("calories", 0)
            categories_set.add(it.get("category", ""))
            preferences_set.add(it.get("preference", ""))
            
            if it["id"] not in item_map:
                item_map[it["id"]] = {
                    "id": it["id"],
                    "name": it["name"],
                    "price": it["price"],
                    "category": it.get("category", ""),
                    "preference": it.get("preference", ""),
                    "calories": it.get("calories", 0),
                    "image_emoji": it.get("image_emoji", "🍽️"),
                    "quantity": 1,
                    "subtotal": it["price"]
                }
            else:
                item_map[it["id"]]["quantity"] += 1
                item_map[it["id"]]["subtotal"] += it["price"]

        items_list = list(item_map.values())
        
        # Scoring Algorithm for Ranking
        # 1. Budget Utilization Score (0 to 45 pts) -> How close to budget
        budget_utilization = total_price / budget
        score = budget_utilization * 45.0
        
        # 2. Preference match score (0 to 30 pts)
        pref_matches = 0
        if preference.lower() != "all":
            for it in combo:
                if it.get("preference", "").lower() == preference.lower():
                    pref_matches += 1
            pref_score = (pref_matches / total_items_count) * 30.0
            score += pref_score
        else:
            score += 15.0 # baseline neutral

        # 3. Portion per person score (0 to 15 pts)
        # Ideal: at least 1 item per person, better if 1-2 items per person
        if total_items_count >= persons:
            score += 15.0
        else:
            score += (total_items_count / persons) * 7.5

        # 4. Variety bonus (0 to 10 pts) -> combination of distinct items & categories (e.g. food + drink)
        if len(categories_set) >= 2:
            score += 10.0
        elif len(item_map) >= 2:
            score += 5.0

        is_exact = (total_price == budget)
        if is_exact:
            score += 10.0 # Extra bonus for exact match

        processed_combos.append({
            "items": items_list,
            "total_price": total_price,
            "total_calories": total_calories,
            "total_items": total_items_count,
            "distinct_items": len(item_map),
            "is_exact_match": is_exact,
            "savings": round(budget - total_price, 2),
            "score": round(score, 2),
            "pref_matches": pref_matches,
            "summary_text": " + ".join([f"{it['quantity']}x {it['name']}" if it['quantity'] > 1 else it['name'] for it in items_list])
        })

    # Sort all combos by total score descending
    processed_combos.sort(key=lambda x: (x["score"], x["total_price"]), reverse=True)

    # Extract Exact Matches
    exact_matches = [c for c in processed_combos if c["is_exact_match"]]
    exact_matches.sort(key=lambda x: x["score"], reverse=True)
    is_exact_available = len(exact_matches) > 0

    # Pick Curated Combos
    # 1. Exact Challenge Combo
    exact_challenge = None
    if exact_matches:
        exact_challenge = exact_matches[0]
    else:
        # Closest possible under budget
        closest_under = sorted(processed_combos, key=lambda x: (x["savings"], -x["score"]))
        if closest_under:
            exact_challenge = closest_under[0]

    # 2. Most Filling Combo (Highest calories within budget)
    filling_candidates = sorted(processed_combos, key=lambda x: (x["total_calories"], x["total_price"]), reverse=True)
    most_filling = filling_candidates[0] if filling_candidates else None

    # 3. Best Value Combo (Balanced variety + high budget utilization + score)
    best_value = processed_combos[0] if processed_combos else None

    # 4. Snack Attack Combo (Has snack or beverage category, light/quick bite)
    snack_candidates = [
        c for c in processed_combos 
        if any(it.get("category") in ["Snacks", "Beverages"] for it in c["items"])
    ]
    snack_candidates.sort(key=lambda x: x["score"], reverse=True)
    snack_attack = snack_candidates[0] if snack_candidates else (processed_combos[1] if len(processed_combos) > 1 else None)

    # 5. Preference Special Combo
    preference_special = None
    if preference.lower() != "all":
        pref_only = [c for c in processed_combos if c["pref_matches"] > 0]
        pref_only.sort(key=lambda x: (x["pref_matches"], x["score"]), reverse=True)
        if pref_only:
            preference_special = pref_only[0]

    best_overall_savings = exact_challenge["savings"] if exact_challenge else budget

    return {
        "budget": budget,
        "preference": preference,
        "persons": persons,
        "exact_matches": exact_matches[:5],
        "is_exact_available": is_exact_available,
        "savings": best_overall_savings,
        "combos": {
            "exact_challenge": exact_challenge,
            "most_filling": most_filling,
            "best_value": best_value,
            "snack_attack": snack_attack,
            "preference_special": preference_special
        },
        "all_ranked_combos": processed_combos[:12]
    }
