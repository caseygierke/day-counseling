
import datetime
from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import login_user, LoginManager, UserMixin, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash

# --------------------------------------
# Define functions
# --------------------------------------

# Define logTo
def logTo(message):
    with open("/home/caseygierke/DayCounseling/pythonlog.txt", "a") as f:
        f.write(f"{datetime.datetime.now()}: {message}\n")

# Define checkNone
def checkNone(object):
    if object == '':
        return None
    else:
        return object

# # # Define getPrevious
# def getPrevious(column, client):
#     if column == None:
#         # Query the last Payment_method for client
#         previousSession = Billing.query.filter(Billing.client_id == client).order_by(Billing.date.desc()).first()

#         # Check that there was a previous session
#         if previousSession != None:
#             # Update the Rate variable from the query results
#             logTo(f'column: {column}, previousSession: {previousSession}, {dir(previousSession)}')
#             return previousSession.column
#     else:
#         return column

# Define
# def getInput(column):
#     column=request.form.get(f'"{column}"')
#     # Check date
#     return = checkNone(column)

# --------------------------------------
# INPUTS
# --------------------------------------

app = Flask(__name__)
app.config["DEBUG"] = True

db = SQLAlchemy(app)

app.secret_key = "oewjisdfklmxciejsdfkl"
login_manager = LoginManager()
login_manager.init_app(app)

# Previous Comment class
class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(4096))

class Billing(db.Model):

    __tablename__ = "billing"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow() - datetime.timedelta(hours=6))
    client_id = db.Column(db.String(50))
    counselor = db.Column(db.String(50), default='CDG')
    time = db.Column(db.Float, default=1)
    mileage = db.Column(db.Float, default=0)
    billed = db.Column(db.String(5), default='n')
    paid = db.Column(db.String(5), default='n')
    rate = db.Column(db.Float, default=50)
    earned = db.Column(db.Float, default=0)
    payment_method = db.Column(db.String(50), nullable=True)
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
    databasename="caseygierke$better_day_billing",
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

# Define billing view
@app.route("/paperwork/billing/")
def billing():
    return render_template("billing.html")

# Define billing form view
@app.route("/paperwork/billing/form/", methods=["GET", "POST"])
def billing_form():

    if request.method == "GET":
        return render_template("billing_form.html")

    if not current_user.is_authenticated:
        return redirect(url_for("/"))

    # Get fields from html form

    # Client_id
    Client_id=request.form.get("client-id")

    # Date
    Date=checkNone(request.form.get("date"))

    # Counselor
    Counselor=checkNone(request.form.get("counselor"))

    # Time
    Time=checkNone(request.form.get("time"))

    # Mileage
    Mileage=checkNone(request.form.get("mileage"))

    # Billed
    Billed=checkNone(request.form.get("billed"))

    # Paid
    Paid=checkNone(request.form.get("paid"))

    # Rate
    Rate=checkNone(request.form.get("rate"))
    # Check if there is a previous rate
    if Rate == None:
        # Query the last rate the client paid
        previousSession = Billing.query.filter(Billing.client_id == Client_id).order_by(Billing.date.desc()).first()
        logTo(f"previousSession: {previousSession} {dir(previousSession)}")

        # Check that there was a previous session
        if previousSession != None:
            # Update the Rate variable from the query results
            Rate = previousSession.rate

    # Earned
    Earned=checkNone(request.form.get("earned"))
    # Check that there is not a supplied value for earned and that we know something about rate
    if Earned == None and Rate != None:
        # Check if we have a time value
        if Time != None:

            # Update the Time and Rate variables to be a float
            Time = float(Time)
            Rate = float(Rate)
            # logTo(f"Time: {Time}, {type(Time)}, Rate: {Rate}, {type(Rate)}")

            # Calculate earnings
            Earned = Rate*Time
        else:
            # Assume time is 1 hour
            Earned = Rate*1

    # Payment_method
    Payment_method=checkNone(request.form.get("payment_method"))
    # Check if there is a previous Payment_method
    if Payment_method == None:
        # Query the last Payment_method for client
        previousSession = Billing.query.filter(Billing.client_id == Client_id).order_by(Billing.date.desc()).first()

        # Check that there was a previous session
        if previousSession != None:
            # Update the Rate variable from the query results
            Payment_method = previousSession.payment_method

    # Notes
    Notes=request.form.get("notes")

    # Build Billing call with appropriate column calls
    sessionInfo = Billing(
                            client_id=Client_id,
                            date=Date,
                            counselor=Counselor,
                            time=Time,
                            mileage=Mileage,
                            billed=Billed,
                            paid=Paid,
                            rate=Rate,
                            earned=Earned,
                            payment_method=Payment_method,
                            notes=Notes
                            )

    # Add everything to the session
    db.session.add(sessionInfo)

    # Commit everything
    db.session.commit()
    return redirect(url_for('billing'))

# Define billing query view
@app.route("/paperwork/billing/query/", methods=["GET", "POST"])
def billing_query():

    # Get data from database
    allRecords = Billing.query.all()
    billedRecords = Billing.query.filter(Billing.billed == 'n')
    unpaidRecords = Billing.query.filter(Billing.paid == 'n').group_by(Billing.client_id)
    previousRate = Billing.query.filter(Billing.client_id == 'max').order_by(Billing.date.desc()).limit(1)

    if request.method == "GET":
        return render_template("billing_query.html",
                    allRecords=allRecords, billedRecords=billedRecords, unpaidRecords=unpaidRecords, previousRate=previousRate)

    if not current_user.is_authenticated:
        return redirect(url_for("/"))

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


