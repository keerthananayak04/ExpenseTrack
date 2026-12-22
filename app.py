from flask import Flask,url_for,render_template,flash,redirect,session
from forms import RegisterForm,LoginForm,AddExpense
from werkzeug.security import generate_password_hash,check_password_hash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


app=Flask(__name__)
app.config['SECRET_KEY']="4263483a7235e01f784def8a8112427395aa47934adbb75913ff0171e513c0e3"
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///expenses.db'



db=SQLAlchemy(app)



class  User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(20),unique=True,nullable=False)
    email=db.Column(db.String(100),unique=True,nullable=False)
    password=db.Column(db.String(30),nullable=False)
    expenses=db.relationship("Expense",backref="owner",lazy=True)
    def __str__(self):
        return f"<User {self.username}>"



class Expense(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    description=db.Column(db.String(100),nullable=False)
    amount=db.Column(db.Float,nullable=False)
    category=db.Column(db.String(50),nullable=False)
    date=db.Column(db.DateTime,default=datetime.now)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    def __str__(self):
        return f"<Expense {self.description} Amount: {self.amount}>"





def check_login():
    if session.get("user_id"):
        return True
    return False



@app.route("/")
def home():
    return render_template('home.html')





@app.route("/dashboard")
def dashboard():
    if check_login():
        total=0
        current_user=session["user_id"]
        user_expenses=Expense.query.filter_by(user_id=current_user).all()
        for expense in user_expenses:
            total+=expense.amount
        count=len(user_expenses)
        categories=[]
        breakdown={}
        for exp in user_expenses:
            categories.append(exp.category)
            if exp.category in breakdown:
                breakdown[exp.category]+=exp.amount
            else:
                breakdown[exp.category]=exp.amount
        ncat=len(set(categories))
        return render_template('dashboard.html',total=total,transaction_count=count,category_count=ncat,spend_by_cat=breakdown)
    else:
        flash("Please Login To Continue!",error)
        return redirect(url_for("login"))




@app.route("/expenses")
def expenses():
    if check_login():
        current_user=session["user_id"]
        user_expenses=Expense.query.filter_by(user_id=current_user).order_by(Expense.date.desc()).all() 
        return render_template('expenses.html',use=user_expenses,id=current_user)
    else:
        flash("Please Login to Continue!","error")
        return redirect(url_for("login"))




@app.route("/expenses/<int:expenses_id>")
def expenses_detail(expenses_id):
    if check_login():
        expense=Expense.query.get_or_404(expenses_id)
        if expense.user_id== session["user_id"]:
            return render_template("single_expense.html",expense=expense)
        flash("Unauthorised User!",error)
        return redirect(url_for("expenses"))
    else:
        flash("Please Login to Continue!","error")
        return redirect(url_for("login"))



@app.route("/add", methods=["POST","GET"])
def add_expenses():
    if check_login():
        form=AddExpense()
        if form.validate_on_submit():
            description=form.description.data
            amount=form.amount.data
            category=form.category.data
            current_user=session["user_id"]
            new_expense=Expense(description=description,amount=amount,category=category,user_id=current_user)
            #save to database
            db.session.add(new_expense)
            db.session.commit()
            flash(f"added expense of {amount} Successfully","success")
            return redirect(url_for("expenses"))
        return render_template("addexpense.html",form=form)
    else:
        flash("Please Login to Continue!","error")
        return redirect(url_for("login"))




@app.route("/dlt/<int:expense_id>")
def delete_expenses(expense_id):
    if check_login():
        expense=Expense.query.get_or_404(expense_id)
        if expense.user_id==session["user_id"]:
            db.session.delete(expense)
            db.session.commit()
            flash(f"Expense of {expense.description} for Rs. {expense.amount} Deleted Successfully.","success")
            return redirect(url_for("expenses"))
        flash("Unauthorized!","error")
        return redirect(url_for("expenses"))
    else:
        flash("Please Login to Continue!","error")
        return redirect(url_for("login"))


@app.route("/register",methods=["GET","POST"])
def register():
    form=RegisterForm()
    if form.validate_on_submit():
        username=form.username.data
        email=form.email.data
        password=form.password.data
#validating if the email and username already exists

        existing_email=User.query.filter_by(email=email).first()
        existing_username=User.query.filter_by(username=username).first()
        if existing_email:
            flash("Email Already Exists! Try Login","error")
            return render_template("register.html",form=form)
        if existing_username:
            flash("username Already Exists! Try a new username","error")
            return render_template("register.html",form=form)


        #Add the user info to database
        user=User(username=username,email=email,password=generate_password_hash(password))
        #save to database
        db.session.add(user)
        db.session.commit()
        flash(f"Account Successfully created for {username}","success ")
        return redirect(url_for("login"))
    return render_template('register.html',form=form)





@app.route("/login",methods=["POST","GET"])
def login():
    form=LoginForm()
    if form.validate_on_submit():
        entered_email=form.email.data
        entered_password=form.password.data
        existing_user=User.query.filter_by(email=entered_email).first()
          
        if existing_user and check_password_hash(existing_user.password,entered_password):
            session['user_id']=existing_user.id
            session['username']=existing_user.username
            flash(f"Welcome back, {existing_user.username}","success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password",'error')
    return render_template("login.html",form=form)




@app.route("/logout")
def logout():
    if check_login():
        session.clear()
        flash("You have been logged out!","success")
        return redirect(url_for("home"))
    else:
        flash("Please Login to Continue!","error")
        return redirect(url_for("login"))



if __name__=="__main__":
    app.run(debug=True)
