
import datetime
from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import login_user, LoginManager, UserMixin, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
import pymysql.cursors
# import environ
import os
import configparser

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

# Define function for getting data from DB
def DB_get(SQL):
	db = pymysql.connect(host=config['mysql']['hostname'], user=config['mysql']['username'], password=config['mysql']['password'], db=config['mysql']['databasename'], charset='utf8mb4', cursorclass=pymysql.cursors.DictCursor, local_infile=True)
	db.autocommit = True

	# Prepare a cursor object using cursor() method
	cursor = db.cursor()
	cursor.execute(SQL)
	result = cursor.fetchall()
	# Disconnect from server
	db.close()
	return result

# Define a database command
def DB(SQL):
    cnxn = pymysql.connect(host=config['mysql']['hostname'], user=config['mysql']['username'], password=config['mysql']['password'], db=config['mysql']['databasename'], charset='utf8mb4', cursorclass=pymysql.cursors.DictCursor, local_infile=True)

    cursor = cnxn.cursor()
    cursor.execute(SQL)
    cnxn.commit()
    cnxn.close()

# Define queryResultToRows
# * Looks like this won't work because we want to report different results and look at different columns
def queryResultToRows(queryResult):

    # Define empty billRows
    rowList = []

    # Initialize variables
    lastClient = queryResult[0]['client_id']
    sessions = 0
    bill = queryResult[0]['earned']

    # logTo('\nNew Session')

    # Loop through queryResult to build out rows
    for record in queryResult:

        # logTo(f"Client #: {record['client_id']}, lastClient: {lastClient}, {bill}")
        if record['client_id'] != lastClient:

            # Log to file
            # logTo(f'Client #: {lastClient}, {bill}')

            # rowList.append(f'Client # {lastClient}:\t{sessions} sessions-\t${bill}')
            rowList.append([lastClient, sessions, bill])
            sessions = 1
            bill = record['earned']
        else:
            sessions += 1
            bill += record['earned']
        lastClient = record['client_id']

    # Add last item
    # rowList.append(f'Client # {lastClient}:\t{sessions} sessions-\t${bill}')
    rowList.append([lastClient, sessions, bill])
    return rowList

# --------------------------------------
# INPUTS
# --------------------------------------

# Define path
path = os.path.abspath(os.path.dirname(__file__))

# Get configuration info
config = configparser.ConfigParser()
config.read(path+os.sep+'config.ini')

app = Flask(__name__)
app.config["DEBUG"] = True

# Create a db object
db = SQLAlchemy(app)

# Create a migration
migrate = Migrate(app, db)

# Get environmental variables
app.secret_key = config['app']['SECRET_KEY']

login_manager = LoginManager()
login_manager.init_app(app)

# --------------------------------------
# Define DB tables
# --------------------------------------

# Previous Comment class
class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(4096))
    posted = db.Column(db.DateTime, default=datetime.datetime.now)

class Billing(db.Model):

    __tablename__ = "billing"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow() - datetime.timedelta(hours=6))
    client_id = db.Column(db.Integer)
    counselor = db.Column(db.String(50), default='CDG')
    time = db.Column(db.Float, default=1)
    mileage = db.Column(db.Float, default=0)
    billed = db.Column(db.String(5), default='n')
    paid = db.Column(db.String(5), default='n')
    rate = db.Column(db.Float, default=60)
    earned = db.Column(db.Float, default=60)
    payment_method = db.Column(db.String(50), nullable=True)
    insurance_billed = db.Column(db.String(5), default='n')
    insurance_paid = db.Column(db.String(5), default='n')
    insurance_amount = db.Column(db.Float)
    date_submitted = db.Column(db.DateTime, nullable=True)
    date_paid = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.String(1000))

# class User(UserMixin):
class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(128))
    password_hash = db.Column(db.String(128))

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return self.username

# all_users = {
#     "admin": User("admin", generate_password_hash("secret")),
#     "bob": User("bob", generate_password_hash("less-secret")),
#     "caroline": User("caroline", generate_password_hash("completely-secret")),
#     "casivio": User("casivio", generate_password_hash("muito")),
# }

@login_manager.user_loader
def load_user(user_id):
    # return all_users.get(user_id)
    return User.query.filter_by(username=user_id).first()

# --------------------------------------
# Setup app variables

SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{config['mysql']['username']}:{config['mysql']['password']}@{config['mysql']['hostname']}/{config['mysql']['databasename']}"

app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
app.config["SQLALCHEMY_POOL_RECYCLE"] = 299
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# --------------------------------------
# Define views
# --------------------------------------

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

# Define paperwork view
@app.route("/emdr/")
def emdr():
    return render_template("emdr.html")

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
    if Earned == None:
        if Rate != None:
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
                Earned = 60
    else:
        Earned = 60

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
                            insurance_billed=None,
                            insurance_paid=None,
                            insurance_amount=None,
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

    # Check for changes to make
    if request.method == 'POST':

        # Get items from billed form
        billedItems = request.form.getlist('billed')

        # Loop through items
        for item in billedItems:

            # Build SQL for needToBillClient
            sql = f"UPDATE billing SET insurance_billed = 'y', date_submitted=NOW() WHERE date = '{item}'"

            # Commit to DB
            DB(sql)

        # Get items from paid form
        unpaidItems = request.form.getlist('paid')

        # Loop through items
        for item in unpaidItems:

            # Build SQL for needToBillClient
            sql = f"UPDATE billing SET insurance_paid = 'y', date_paid=NOW() WHERE date = '{item}'"

            # Commit to DB
            DB(sql)

        # I'm not sure what is supposed to happen here
        return render_template("billing.html")

    # Get data from database
    allRecords = Billing.query.all()
    billedRecords = Billing.query.filter(Billing.billed == 'n')
    unpaidRecords = Billing.query.filter(Billing.paid == 'n').group_by(Billing.client_id)
    previousRate = Billing.query.filter(Billing.client_id == 'max').order_by(Billing.date.desc()).limit(1)

    # Build SQL for needToBillClient
    sql = "SELECT * FROM billing WHERE paid = 'n' ORDER BY client_id"
    # Query DB
    needToBillClient = DB_get(sql)
    # Build rows for frontend
    billRowsClient = queryResultToRows(needToBillClient)

    # Build SQL for needToBillInsurance
    sql = "SELECT * FROM billing WHERE insurance_billed = 'n' ORDER BY client_id, date"
    # Query DB
    needToBillInsurance = DB_get(sql)

    # Build SQL for pendingInsurance
    sql = "SELECT * FROM billing WHERE insurance_paid = 'n' ORDER BY client_id, date"
    # Query DB
    pendingInsurance = DB_get(sql)

    # Send to frontend
    if request.method == "GET":
        return render_template("billing_query.html",
                    allRecords=allRecords,
                    billedRecords=billedRecords,
                    unpaidRecords=unpaidRecords,
                    previousRate=previousRate,
                    billRowsClient=billRowsClient,
                    # billRowsInsurance=billRowsInsurance,
                    needToBillInsurance=needToBillInsurance,
                    pendingInsurance=pendingInsurance
                    )

    if not current_user.is_authenticated:
        return redirect(url_for("/"))

@app.route("/blog/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        # return render_template("main_page.html", comments=comments)
        # return render_template("main_page.html", comments=Comment.query.all())
        return render_template("main_page.html", comments=Comment.query.all())
    if not current_user.is_authenticated:
        return redirect(url_for('blog'))

    comment = Comment(content=request.form["contents"])
    db.session.add(comment)
    db.session.commit()
    return redirect(url_for('index'))

@app.route("/login/", methods=["GET", "POST"])
def login():

    # Check request method
    if request.method == "GET":
        return render_template("login_page.html", error=False)

    # Get user from form
    user = load_user(request.form["username"])

    # Return if no user is entered
    if user is None:
        return render_template("login_page.html", error=True)

    # Return to login page if password does not match
    if not user.check_password(request.form["password"]):
        return render_template("login_page.html", error=True)

    # Log user in if correct
    login_user(user)
    return redirect(url_for('home'))

@app.route("/logout/")
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))
