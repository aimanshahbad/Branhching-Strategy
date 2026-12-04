
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, request

api = Blueprint("api", __name__)


@api.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "UP",
        "message": "Payment API is running"
    }), 200


@api.route("/payments", methods=["POST"])
def create_payment():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    amount = data.get("amount")
    currency = data.get("currency")

    # Validate amount
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or amount <= 0
    ):
        return jsonify({"error": "Amount must be greater than zero"}), 400

    # Validate currency
    if (
        not isinstance(currency, str)
        or len(currency) != 3
        or not currency.isalpha()
    ):
        return jsonify({"error": "Invalid currency"}), 400

    payment_id = str(uuid4())

    payment = {
        "payment_id": payment_id,
        "amount": amount,
        "currency": currency.upper(),
        "status": "PENDING"
    }

    current_app.config["PAYMENTS"][payment_id] = payment

    return jsonify(payment), 201


@api.route("/payments/<payment_id>", methods=["GET"])
def get_payment(payment_id):

    payment = current_app.config["PAYMENTS"].get(payment_id)

    if payment is None:
        return jsonify({"error": "Payment not found"}), 404

    return jsonify(payment), 200
