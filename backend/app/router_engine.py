from typing import Literal

ComplexityLevel = Literal["low", "medium", "high"]
LanguageCode = Literal["fr", "en"]

BASE_MODELS = [
    {
        "id": "small",
        "cost": 0.0004,
        "time": 0.8,
        "energy": 0.2,
        "quality": {"low": 92, "medium": 71, "high": 48},
        "eu": True,
    },
    {
        "id": "medium",
        "cost": 0.0021,
        "time": 1.9,
        "energy": 0.6,
        "quality": {"low": 95, "medium": 90, "high": 78},
        "eu": True,
    },
    {
        "id": "large",
        "cost": 0.0061,
        "time": 3.4,
        "energy": 1.5,
        "quality": {"low": 96, "medium": 94, "high": 93},
        "eu": True,
    },
]

HIGH_KEYWORDS = ["contrat", "juridique", "migration", "code", "sql", "contract", "legal", "script"]
MEDIUM_KEYWORDS = ["rédige", "analyse", "draft", "write", "analyze"]
LOW_KEYWORDS = ["résume", "classe", "extrait", "summarize", "classify", "extract"]


def count_words(text: str) -> int:
    trimmed = text.strip()
    return len(trimmed.split()) if trimmed else 0


def detect_complexity(text: str, word_count: int) -> ComplexityLevel:
    lower = text.lower()
    if any(kw in lower for kw in HIGH_KEYWORDS):
        return "high"
    if any(kw in lower for kw in MEDIUM_KEYWORDS):
        return "medium"
    if any(kw in lower for kw in LOW_KEYWORDS):
        return "medium" if word_count > 200 else "low"
    if word_count > 200:
        return "high"
    if word_count > 40:
        return "medium"
    return "low"


def model_label(model_key: str, lang: LanguageCode) -> str:
    labels = {
        "fr": {
            "small": "Petit modèle (UE)",
            "medium": "Modèle moyen (UE)",
            "large_eu": "Gros modèle (UE)",
            "large_global": "Gros modèle",
        },
        "en": {
            "small": "Small model (EU)",
            "medium": "Medium model (EU)",
            "large_eu": "Large model (EU)",
            "large_global": "Large model",
        },
    }
    return labels[lang][model_key]


def build_explanation(
    complexity: ComplexityLevel,
    chosen_id: str,
    chosen_key: str,
    quality: int,
    threshold: int,
    meets_threshold: bool,
    ratio: int,
    lang: LanguageCode,
) -> str:
    comp_names = {
        "fr": {"low": "simple", "medium": "intermédiaire", "high": "élevée"},
        "en": {"low": "low", "medium": "medium", "high": "high"},
    }
    comp = comp_names[lang][complexity]
    chosen_name = model_label(chosen_key, lang).lower()

    if lang == "en":
        if not meets_threshold:
            return (
                f"The task has {comp} complexity and no model reaches your {threshold}/100 threshold. "
                f"The {chosen_name} was selected as it provides the highest available quality ({quality}/100)."
            )
        if complexity == "low" and chosen_id == "small":
            return (
                f"The task is simple: a small model is enough. Estimated quality is {quality}/100, "
                f"above your {threshold} threshold, while a large model would have cost about {ratio} times more."
            )
        extra = (
            "This is already the most capable model within your selected scope."
            if chosen_id == "large"
            else f"A large model would have cost roughly {ratio} times more."
        )
        return (
            f"The task has {comp} complexity: the {chosen_name} is the most frugal option meeting your "
            f"threshold ({quality}/100 vs. {threshold} required). {extra}"
        )

    if not meets_threshold:
        return (
            f"La tâche présente une complexité {comp} et aucun modèle n'atteint votre seuil de {threshold}/100. "
            f"Le {chosen_name} a été retenu car il offre la meilleure qualité disponible ({quality}/100)."
        )
    if complexity == "low" and chosen_id == "small":
        return (
            f"La tâche est simple : un petit modèle suffit. Qualité estimée {quality}/100, "
            f"au-dessus de votre seuil de {threshold}, et un gros modèle aurait coûté environ {ratio} fois plus."
        )
    extra_fr = (
        "Il s'agit déjà du modèle le plus puissant disponible dans votre périmètre."
        if chosen_id == "large"
        else f"Un gros modèle aurait coûté environ {ratio} fois plus cher."
    )
    return (
        f"La tâche présente une complexité {comp} : le {chosen_name} est l'option la plus sobre qui atteint "
        f"votre seuil ({quality}/100 pour {threshold} demandés). {extra_fr}"
    )


def route_request(
    prompt: str,
    threshold: int = 85,
    eu_only: bool = True,
    lang: LanguageCode = "fr",
) -> dict:
    words = count_words(prompt)
    is_long = words > 200
    cost_multiplier = 3.5 if is_long else 1.0
    complexity = detect_complexity(prompt, words)

    candidates = []
    for m in BASE_MODELS:
        is_large = m["id"] == "large"
        model_key = ("large_eu" if eu_only else "large_global") if is_large else m["id"]
        eu_surcharge = 1.1 if (is_large and eu_only) else 1.0
        final_cost = round(m["cost"] * eu_surcharge * cost_multiplier, 6)
        q = m["quality"][complexity]
        candidates.append(
            {
                "id": m["id"],
                "model_key": model_key,
                "model_label": model_label(model_key, lang),
                "cost": final_cost,
                "time": m["time"],
                "energy": m["energy"],
                "quality": q,
                "meets_threshold": q >= threshold,
            }
        )

    eligible = [c for c in candidates if c["meets_threshold"]]
    chosen = min(eligible, key=lambda c: c["cost"]) if eligible else candidates[-1]
    large_candidate = candidates[-1]
    ratio = max(1, round(large_candidate["cost"] / chosen["cost"]))

    explanation = build_explanation(
        complexity=complexity,
        chosen_id=chosen["id"],
        chosen_key=chosen["model_key"],
        quality=chosen["quality"],
        threshold=threshold,
        meets_threshold=chosen["meets_threshold"],
        ratio=ratio,
        lang=lang,
    )

    return {
        "words": words,
        "is_long": is_long,
        "complexity": complexity,
        "threshold": threshold,
        "eu_only": eu_only,
        "ratio": ratio,
        "chosen": chosen,
        "candidates": candidates,
        "explanation": explanation,
        "mode": "simulation",
    }
