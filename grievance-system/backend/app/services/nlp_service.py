from transformers import pipeline

classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"
)

CATEGORIES = [
    "Water Supply",
    "Roads and Infrastructure",
    "Electricity",
    "Sanitation",
    "Other"
]


def classify_text(text):
    result = classifier(text, CATEGORIES)

    top_category = result["labels"][0]
    confidence = result["scores"][0]

    urgency = "High" if confidence > 0.7 else "Medium"

    return {
        "category": top_category,
        "confidence": confidence,
        "urgency": urgency
    }