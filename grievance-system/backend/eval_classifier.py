import csv
from sklearn.metrics import classification_report
from app.services.nlp_service import classify_text

rows = list(csv.DictReader(open("test_grievances.csv", encoding="utf-8")))
y_true = [r["department"] for r in rows]
results = [classify_text(r["text"]) for r in rows]
y_pred = [r["category"] for r in results]

print("Methods used:", {r.get("method", "transformer") for r in results})
print(classification_report(y_true, y_pred, digits=3, zero_division=0))
