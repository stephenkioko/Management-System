from flask import render_template, request, redirect, url_for, flash, session
from flask_login import login_user, login_required, current_user, logout_user
from app import app, db
from app.models import Users,Members

@app.route('/')
def index():
    return render_template('signup.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        if Users.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('signup'))
        user = Users(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    username = request.form['username']
    password = request.form['password']

    user = Users.query.filter_by(username=username).first()
    if user and user.check_password(password):
        login_user(user)

        if user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))

    flash("invalid credentials")
    return redirect(url_for('login'))




@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash("Access denied!, Admins  Only")
        return redirect(url_for('user_dashboard'))

    page = request.args.get('page', 1, type=int)
    per_page = 4
    pagination = Members.query.order_by(Members.id.asc()).paginate(page=page, per_page=per_page)
    members = pagination.items

    return render_template('admin_dashboard.html', pagination=pagination, members=members)

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    if current_user.role != 'user':
        flash("Authorised access!")
        return redirect(url_for('login'))
    members = Members.query.filter_by(user_id=current_user.id).all()
    return render_template('user_dashboard.html', members=members)

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_member():
    if request.method == 'POST':
        fname = request.form.get('fname')
        lname = request.form.get('lname')
        email = request.form.get('email')
        department = request.form.get('department')
        gender = request.form.get('gender')

        member = Members(fname=fname, lname=lname, email=email,department=department, gender=gender, user_id=current_user.id)
        db.session.add(member)
        db.session.commit()

        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'user':
            return redirect(url_for('user_dashboard'))
    return render_template('add_member.html')

@app.route('/delete/<int:id>', methods=['GET', 'POST'])
@login_required
def delete_member(id):
    member = Members.query.get_or_404(id)
    db.session.delete(member)
    db.session.commit()
    flash('Member deleted')
    return redirect(url_for('admin_dashboard'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_member(id):
    member = Members.query.get_or_404(id)
    if request.method == 'POST':
        member.fname = request.form['fname']
        member.lname = request.form['lname']
        member.email = request.form['email']
        member.department = request.form['department']
        member.gender = request.form['gender']
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_member.html', member=member)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))