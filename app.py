import os
from datetime import datetime, date
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
database_url = os.environ.get("DATABASE_URL", "sqlite:///hotel.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(20), unique=True, nullable=False)
    room_type = db.Column(db.String(80), nullable=False)
    price = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, default=2)
    status = db.Column(db.String(20), default="Bo'sh")

class Guest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(120))
    bookings = db.relationship("Booking", backref="guest", lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey("guest.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id"), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default="Kutilmoqda")
    payment_status = db.Column(db.String(30), default="To'lanmagan")
    room = db.relationship("Room", backref="bookings")

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    rooms = Room.query.order_by(Room.number).all()
    available = Room.query.filter_by(status="Bo'sh").count()
    bookings_count = Booking.query.count()
    return render_template("index.html", rooms=rooms, available=available, bookings_count=bookings_count)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        admin = Admin.query.filter_by(username=request.form["username"].strip()).first()
        if admin and check_password_hash(admin.password_hash, request.form["password"]):
            session["admin_id"] = admin.id
            session["admin_name"] = admin.username
            return redirect(url_for("dashboard"))
        flash("Login yoki parol noto'g'ri.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        rooms=Room.query.count(),
        guests=Guest.query.count(),
        bookings=Booking.query.count(),
        pending=Booking.query.filter_by(status="Kutilmoqda").count(),
        recent=Booking.query.order_by(Booking.id.desc()).limit(8).all()
    )

@app.route("/rooms")
def rooms():
    return render_template("rooms.html", rooms=Room.query.order_by(Room.number).all())

@app.route("/rooms/add", methods=["POST"])
@login_required
def add_room():
    try:
        room = Room(number=request.form["number"].strip(), room_type=request.form["room_type"],
                    price=float(request.form["price"]), capacity=int(request.form["capacity"]))
        db.session.add(room)
        db.session.commit()
        flash("Xona muvaffaqiyatli qo'shildi.", "success")
    except Exception:
        db.session.rollback()
        flash("Ma'lumot xato yoki xona raqami avvaldan mavjud.", "danger")
    return redirect(url_for("rooms"))

@app.route("/book", methods=["GET", "POST"])
def book():
    available_rooms = Room.query.filter_by(status="Bo'sh").all()
    if request.method == "POST":
        try:
            check_in = date.fromisoformat(request.form["check_in"])
            check_out = date.fromisoformat(request.form["check_out"])
            room = db.session.get(Room, int(request.form["room_id"]))
            if not room or room.status != "Bo'sh" or check_out <= check_in or check_in < date.today():
                raise ValueError()
            guest = Guest(full_name=request.form["full_name"].strip(),
                          phone=request.form["phone"].strip(),
                          email=request.form.get("email", "").strip())
            db.session.add(guest)
            db.session.flush()
            booking = Booking(guest_id=guest.id, room_id=room.id,
                              check_in=check_in, check_out=check_out)
            room.status = "Band"
            db.session.add(booking)
            db.session.commit()
            flash("Bron so'rovingiz qabul qilindi! Administrator tasdiqlaydi.", "success")
            return redirect(url_for("index"))
        except Exception:
            db.session.rollback()
            flash("Ma'lumotlarni tekshiring. Sana yoki xona tanlashda xatolik bor.", "danger")
    return render_template("book.html", rooms=available_rooms)

@app.route("/bookings")
@login_required
def bookings():
    all_bookings = Booking.query.order_by(Booking.id.desc()).all()
    return render_template("bookings.html", bookings=all_bookings)

@app.route("/booking/<int:booking_id>/status", methods=["POST"])
@login_required
def booking_status(booking_id):
    booking = db.get_or_404(Booking, booking_id)
    status = request.form["status"]
    if status in ["Tasdiqlandi", "Bekor qilindi", "Kutilmoqda"]:
        booking.status = status
        if status == "Bekor qilindi":
            booking.room.status = "Bo'sh"
        elif status == "Tasdiqlandi":
            booking.room.status = "Band"
        db.session.commit()
        flash("Bron holati yangilandi.", "success")
    return redirect(url_for("bookings"))

@app.route("/booking/<int:booking_id>/payment", methods=["POST"])
@login_required
def payment_status(booking_id):
    booking = db.get_or_404(Booking, booking_id)
    booking.payment_status = "To'langan" if request.form.get("paid") == "yes" else "To'lanmagan"
    db.session.commit()
    flash("To'lov holati yangilandi.", "success")
    return redirect(url_for("bookings"))

@app.route("/guests")
@login_required
def guests():
    return render_template("guests.html", guests=Guest.query.order_by(Guest.id.desc()).all())

@app.cli.command("init-db")
def init_db():
    with app.app_context():
        db.create_all()
        if not Admin.query.filter_by(username="admin").first():
            db.session.add(Admin(username="admin", password_hash=generate_password_hash("Hotel2026!")))
        if Room.query.count() == 0:
            db.session.add_all([
                Room(number="101", room_type="Standart", price=250000, capacity=2),
                Room(number="102", room_type="Deluxe", price=400000, capacity=2),
                Room(number="201", room_type="Oilaviy", price=550000, capacity=4),
                Room(number="202", room_type="VIP", price=750000, capacity=2),
            ])
        db.session.commit()
        print("Baza tayyor. Admin: admin / Hotel2026!")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
