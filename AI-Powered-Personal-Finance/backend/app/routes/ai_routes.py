from flask import Blueprint, request, jsonify
from ..auth import token_required
from ..models import Transaction
from ..ai import categorize, parse_natural_language, predict_next_month, anomaly

ai_bp = Blueprint("ai", __name__)

@ai_bp.post("/categorize")
@token_required
def ai_categorize(user):
    text = (request.get_json() or {}).get("text", "")
    if not text:
        return jsonify({"error": "Text is required"}), 400
    return jsonify({"category": categorize(text)})

@ai_bp.post("/parse")
@token_required
def ai_parse(user):
    text = (request.get_json() or {}).get("text", "")
    if not text:
        return jsonify({"error": "Text is required"}), 400
    return jsonify(parse_natural_language(text))

@ai_bp.get("/prediction")
@token_required
def prediction(user):
    rows = Transaction.query.filter_by(user_id=user.id, type="expense").order_by(Transaction.date.asc()).all()
    totals = {}
    for r in rows:
        key = r.date.strftime("%Y-%m")
        totals[key] = totals.get(key, 0) + r.amount
    prediction_value = predict_next_month(list(totals.values()))
    return jsonify({"prediction": prediction_value, "monthly_expenses": totals})

@ai_bp.get("/anomaly")
@token_required
def anomaly_check(user):
    rows = Transaction.query.filter_by(user_id=user.id, type="expense").order_by(Transaction.date.asc()).all()
    return jsonify(anomaly([r.amount for r in rows]))
