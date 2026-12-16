from flask import Flask
from flask_cors import CORS
from .extensions import db

def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")
    CORS(app)

    db.init_app(app)

    from .routes.auth_routes import auth_bp
    from .routes.transaction_routes import transaction_bp
    from .routes.budget_routes import budget_bp
    from .routes.ai_routes import ai_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(transaction_bp, url_prefix="/api/transactions")
    app.register_blueprint(budget_bp, url_prefix="/api/budgets")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")

    with app.app_context():
        db.create_all()

    @app.get("/api/health")
    def health():
        return {"status": "ok", "message": "Finance API is running"}

    return app
