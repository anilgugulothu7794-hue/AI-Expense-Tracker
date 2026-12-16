from datetime import date
from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import Transaction
from ..auth import token_required

transaction_bp = Blueprint("transactions", __name__)

def serialize(t):
    return {
        "id": t.id, "amount": t.amount, "type": t.type, "category": t.category,
        "description": t.description, "payment_method": t.payment_method,
        "date": t.date.isoformat()
    }

@transaction_bp.get("")
@token_required
def list_transactions(user):
    rows = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.date.desc(), Transaction.id.desc()).all()
    return jsonify([serialize(x) for x in rows])

@transaction_bp.post("")
@token_required
def create_transaction(user):
    data = request.get_json() or {}
    try:
        amount = float(data["amount"])
        tx_date = date.fromisoformat(data.get("date", date.today().isoformat()))
    except Exception:
        return jsonify({"error": "Invalid amount or date"}), 400

    tx_type = data.get("type", "expense")
    if tx_type not in ("income", "expense"):
        return jsonify({"error": "Type must be income or expense"}), 400

    t = Transaction(
        user_id=user.id, amount=amount, type=tx_type,
        category=data.get("category", "Other"),
        description=data.get("description", ""),
        payment_method=data.get("payment_method", "Other"),
        date=tx_date
    )
    db.session.add(t)
    db.session.commit()
    return jsonify(serialize(t)), 201

@transaction_bp.delete("/<int:tx_id>")
@token_required
def delete_transaction(user, tx_id):
    t = Transaction.query.filter_by(id=tx_id, user_id=user.id).first()
    if not t:
        return jsonify({"error": "Transaction not found"}), 404
    db.session.delete(t)
    db.session.commit()
    return jsonify({"message": "Deleted"})
