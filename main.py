from flask import Flask
from config import SECRET_KEY
from routes.transactions import transaction_bp
from routes.accounts import account_bp
from routes.categories import category_bp
from routes.budgets import budget_bp
from auth.auth import auth_bp

def create_app():
    app = Flask(__name__)
    
    app.secret_key = SECRET_KEY
    
    # register blueprint
    app.register_blueprint(auth_bp)
    app.register_blueprint(transaction_bp, url_prefix="/transactions")
    app.register_blueprint(account_bp, url_prefix="/accounts")
    app.register_blueprint(category_bp, url_prefix="/categories")
    app.register_blueprint(budget_bp, url_prefix="/budgets")
    
    return app
    
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)