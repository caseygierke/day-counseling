
# A very simple Flask Hello World app for you to get started with...

from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import login_user, LoginManager, UserMixin, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["DEBUG"] = True

db = SQLAlchemy(app)

app.secret_key = "oewjisdfklmxciejsdfkl"
login_manager = LoginManager()
login_manager.init_app(app)

class Comment(db.Model):

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(4096))

class Billing(db.Model):

    __tablename__ = "billing"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime)
    client_id = db.Column(db.String(50))
    counselor = db.Column(db.String(50))
    time = db.Column(db.Float)
    mileage = db.Column(db.Float)
    billed = db.Column(db.Boolean)
    paid = db.Column(db.Boolean)
    rate = db.Column(db.Float)
    earned = db.Column(db.Float)
    payment_method = db.Column(db.String(50))
    notes = db.Column(db.String(1000))

class User(UserMixin):

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return self.username

all_users = {
    "admin": User("admin", generate_password_hash("secret")),
    "bob": User("bob", generate_password_hash("less-secret")),
    "caroline": User("caroline", generate_password_hash("completely-secret")),
    "casivio": User("casivio", generate_password_hash("muito")),
}

@login_manager.user_loader
def load_user(user_id):
    return all_users.get(user_id)

SQLALCHEMY_DATABASE_URI = "mysql+mysqlconnector://{username}:{password}@{hostname}/{databasename}".format(
    username="caseygierke",
    password="m3ntalH3!",
    hostname="caseygierke.mysql.pythonanywhere-services.com",
    databasename="caseygierke$comments",
)
app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
app.config["SQLALCHEMY_POOL_RECYCLE"] = 299
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Define home view
@app.route("/")
def home():
    return render_template("home.html")

# Define about view
@app.route("/about/")
def about():
    return render_template("about.html")

# Define services view
@app.route("/services/")
def services():
    return render_template("services.html")

# Define contact view
@app.route("/contact/")
def contact():
    return render_template("contact.html")

# Define paperwork view
@app.route("/paperwork/")
def paperwork():
    return render_template("paperwork.html")

@app.route("/blog/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        # return render_template("main_page.html", comments=comments)
        return render_template("main_page.html", comments=Comment.query.all())
    if not current_user.is_authenticated:
        return redirect(url_for('blog'))

    comment = Comment(content=request.form["contents"])
    db.session.add(comment)
    db.session.commit()
    return redirect(url_for('index'))

@app.route("/login/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login_page.html", error=False)

    username = request.form["username"]
    if username not in all_users:
        return render_template("login_page.html", error=True)
    user = all_users[username]

    if not user.check_password(request.form["password"]):
        return render_template("login_page.html", error=True)

    login_user(user)
    return redirect(url_for('home'))

@app.route("/logout/")
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


