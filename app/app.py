from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from authlib.integrations.flask_client import OAuth
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# Database
DB_USER = os.environ.get("DB_USER", "todouser")
DB_PASS = os.environ.get("DB_PASS", "todopassword")
DB_HOST = os.environ.get("DB_HOST", "postgres.todo-app.svc.cluster.local")
DB_NAME = os.environ.get("DB_NAME", "tododb")

app.config["SQLALCHEMY_DATABASE_URI"] = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Keycloak OIDC
KEYCLOAK_URL      = os.environ.get("KEYCLOAK_URL", "http://keycloak.local")
KEYCLOAK_REALM    = os.environ.get("KEYCLOAK_REALM", "myrealm")
KEYCLOAK_CLIENT_ID     = os.environ.get("KEYCLOAK_CLIENT_ID", "todo-app")
KEYCLOAK_CLIENT_SECRET = os.environ.get("KEYCLOAK_CLIENT_SECRET", "todo-app-secret")

oauth = OAuth(app)
keycloak = oauth.register(
    name="keycloak",
    client_id=KEYCLOAK_CLIENT_ID,
    client_secret=KEYCLOAK_CLIENT_SECRET,
    server_metadata_url=f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/.well-known/openid-configuration",
    client_kwargs={"scope": "openid profile email"},
)

# Model
class Todo(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    title    = db.Column(db.String(200), nullable=False)
    done     = db.Column(db.Boolean, default=False)
    username = db.Column(db.String(100), nullable=False)

with app.app_context():
    db.create_all()

# Routes
@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    todos = Todo.query.filter_by(username=session["user"]).all()
    return render_template("index.html", todos=todos, user=session["user"])

@app.route("/login")
def login():
    redirect_uri = url_for("auth_callback", _external=True)
    return keycloak.authorize_redirect(redirect_uri)

@app.route("/auth/callback")
def auth_callback():
    token    = keycloak.authorize_access_token()
    userinfo = token.get("userinfo")
    session["user"] = userinfo.get("preferred_username", "unknown")
    return redirect(url_for("index"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return redirect(url_for("login"))
    title = request.form.get("title", "").strip()
    if title:
        todo = Todo(title=title, username=session["user"])
        db.session.add(todo)
        db.session.commit()
    return redirect(url_for("index"))

@app.route("/done/<int:todo_id>")
def toggle(todo_id):
    if "user" not in session:
        return redirect(url_for("login"))
    todo = Todo.query.get_or_404(todo_id)
    if todo.username == session["user"]:
        todo.done = not todo.done
        db.session.commit()
    return redirect(url_for("index"))

@app.route("/delete/<int:todo_id>")
def delete(todo_id):
    if "user" not in session:
        return redirect(url_for("login"))
    todo = Todo.query.get_or_404(todo_id)
    if todo.username == session["user"]:
        db.session.delete(todo)
        db.session.commit()
    return redirect(url_for("index"))

@app.route("/healthz")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
