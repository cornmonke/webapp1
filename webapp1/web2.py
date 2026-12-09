from flask import Flask, render_template, redirect, session, url_for, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
app = Flask(__name__)
app.secret_key="y4resdckuyorutycghnblj5"
app.permanent_session_lifetime = timedelta(days=1)

#qoder sql implementation
# relative sqlite path resolves to webapp1/instance/reviews.db
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///reviews.db"
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, default="Anonymous")
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.String(300))
    created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

def init_db():
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        db.session.add(User(username="admin",
                            password_hash=generate_password_hash("admin")))
        db.session.commit()

@app.cli.command("init-db")
def init_db_command():
    init_db()
    print("Database initialized; admin user ready.")

@app.route('/')
def index():
    session["pagenum"]=1
    session["login"]=False
    return redirect(url_for('home'))

@app.route('/home')
def home():
    pagenum=session.get("pagenum",1)
    match pagenum:
        case 1:
            return render_template('home/home.html')
        case 2:
            return render_template('home/monkey.html')
        case 3:
            return render_template('home/laptop.html')
        case 4:
            return render_template('home/desktop.html')
        case 5:
            return render_template('home/photos.html')
        case 6:
            return render_template('home/earbuds.html')
        case 7:
            return render_template('home/planner.html')
        case 8:
            return render_template('home/watch.html')
        case 9:
            return render_template('home/lego.html')
        case 10:
            return render_template('home/ball.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/monkey')
def monkey():
    session["pagenum"]=2
    return redirect(url_for('home'))

@app.route('/laptop')
def laptop():
    session["pagenum"]=3
    return redirect(url_for('home'))

@app.route('/desktop')
def desktop():
    session["pagenum"]=4
    return redirect(url_for('home'))

@app.route('/photos')
def photos():
    session["pagenum"]=5
    return redirect(url_for('home'))

@app.route('/earbuds')
def earbuds():
    session["pagenum"]=6
    return redirect(url_for('home'))

@app.route('/planner')
def planner():
    session["pagenum"]=7
    return redirect(url_for('home'))

@app.route('/watch')
def watch():
    session["pagenum"]=8
    return redirect(url_for('home'))

@app.route('/lego')
def lego():
    session["pagenum"]=9
    return redirect(url_for('home'))

@app.route('/ball')
def ball():
    session["pagenum"]=10
    return redirect(url_for('home'))

@app.route('/review', methods=['POST','GET'])
def review():
    if session.get("reviewed"):
        return render_template('submitted.html', name=session.get("review_name",""))
    if request.method =="POST":
        rating=request.form.get("rating", type=int)
        if rating is None or rating<1 or rating>5:
            return render_template('review.html', fail=True)
        name=(request.form.get("name","").strip() or "Anonymous")[:50]
        comment=request.form.get("comments","").strip()[:200]
        db.session.add(Review(name=name, rating=rating, comment=comment))
        db.session.commit()
        session["reviewed"]=True
        session["review_name"]=name
        return render_template('submitted.html', name=name)
    return render_template('review.html')

#username is admin
#password is admin
@app.route('/admin', methods=['POST','GET'])
def admin():
    if session.get("logged_in"):
        reviews=Review.query.order_by(Review.created.desc()).all()
        return render_template('admin.html', reviews=reviews)
    attempts = session.get("attempts", 3)
    if attempts<=0:
        return render_template('login.html', fail=True, attempts=attempts)
    if request.method =="POST":
        name=request.form.get("name","")
        pwd=request.form.get("pwd","")
        user=User.query.filter_by(username=name).first()
        if user and check_password_hash(user.password_hash, pwd):
            session["logged_in"]=True
            session["attempts"]=3
            return redirect(url_for("admin"))
        attempts-=1
        session["attempts"]=attempts
        return render_template('login.html', fail=True, attempts=attempts)
    return render_template('login.html', fail=False, attempts=attempts)

@app.route('/admin/delete/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    if not session.get("logged_in"):
        return redirect(url_for("admin"))
    review=db.get_or_404(Review, review_id)
    db.session.delete(review)
    db.session.commit()
    return redirect(url_for("admin"))

@app.route('/logout')
def logout():
    session.pop("logged_in", None)
    return redirect(url_for("home"))

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True,host="0.0.0.0",port=5000)
