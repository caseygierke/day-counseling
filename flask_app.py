
# A very simple Flask Hello World app for you to get started with...

from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["DEBUG"] = True

db = SQLAlchemy(app)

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

SQLALCHEMY_DATABASE_URI = "mysql+mysqlconnector://{username}:{password}@{hostname}/{databasename}".format(
    username="caseygierke",
    password="m3ntalH3!",
    hostname="caseygierke.mysql.pythonanywhere-services.com",
    databasename="caseygierke$comments",
)
app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
app.config["SQLALCHEMY_POOL_RECYCLE"] = 299
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        # return render_template("main_page.html", comments=comments)
        return render_template("main_page.html", comments=Comment.query.all())
    comment = Comment(content=request.form["contents"])
    db.session.add(comment)
    db.session.commit()
    return redirect(url_for('index'))

@app.route("/login/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login_page.html", error=False)

    if request.form["username"] != "admin" or request.form["password"] != "secret":
        return render_template("login_page.html", error=True)

    return redirect(url_for('index'))
