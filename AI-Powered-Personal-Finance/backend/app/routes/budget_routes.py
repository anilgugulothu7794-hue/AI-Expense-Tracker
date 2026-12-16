from datetime import datetime
from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import Budget
from ..auth import token_required

budget_bp = Blueprint("budgets", __name__)

@budget_bp.get("")
@token_required
def list_budgets(user):
    rows = Budget.query.filter_by(user_id=user.id).order_by(Budget.year.desc(), Budget.month.desc()).all()
    return jsonify([{
        "id": x.id, "category": x.category, "amount": x.amount,
        "month": x.month, "year": x.year
    } for x in rows])

@budget_bp.post("")
@token_required
def create_budget(user):
    data = request.get_json() or {}
    now = datetime.now()
    try:
        amount = float(data["amount"])
        month = int(data.get("month", now.month))
        year = int(data.get("year", now.year))
    except Exception:
        return jsonify({"error": "Invalid budget data"}), 400

    b = Budget(user_id=user.id, category=data.get("category", "Other"),
               amount=amount, month=month, year=year)
    db.session.add(b)
    db.session.commit()
    return jsonify({"id": b.id, "message": "Budget created"}), 201
