from flask import Flask,render_template,request,redirect,url_for,session
from flask_sqlalchemy import SQLAlchemy
import os
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
matplotlib.use('Agg')
import io, base64

app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
db = SQLAlchemy(app)
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = '8313de92525093100d1754943534d661'

class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.Text, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), nullable=False)

    role = db.relationship('Role', backref='users')
    profile = db.relationship('UProfile', backref='user', uselist=False)
    applications = db.relationship('Application', backref='user')

class UProfile(db.Model):
    __tablename__ = 'u_profile'

    uid = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    sem = db.Column(db.Integer, nullable=False)
    branch = db.Column(db.Text, nullable=False)
    cgpa = db.Column(db.Numeric, nullable=False)
    resume = db.Column(db.Text, nullable=False)

class Company(db.Model):
    __tablename__ = 'company'

    c_id = db.Column(db.Integer, primary_key=True)
    c_name = db.Column(db.Text, nullable=False)
    c_email = db.Column(db.Text, unique=True, nullable=False)
    c_pwd = db.Column(db.Text, nullable=False)
    per = db.Column(db.Integer)

    profile = db.relationship('CProfile', backref='company', uselist=False)
    drives = db.relationship('Drive', backref='company')

class CProfile(db.Model):
    __tablename__ = 'c_profile'

    c_id = db.Column(db.Integer, db.ForeignKey('company.c_id'), primary_key=True)
    logo = db.Column(db.Text)
    overview = db.Column(db.Text)

class Drive(db.Model):
    __tablename__ = 'drive'

    dr_id = db.Column(db.Integer, primary_key=True)
    dr_name = db.Column(db.Text, nullable=False)
    title = db.Column(db.Text, nullable=False)
    min_cgpa=db.Column(db.Text, nullable=False)
    desc = db.Column(db.Text)
    deadline = db.Column(db.Text, nullable=False)
    status=db.Column(db.Text)
    c_id = db.Column(db.Integer, db.ForeignKey('company.c_id'), nullable=False)

    applications = db.relationship('Application', backref='drive')

class Application(db.Model):
    __tablename__ = 'application'

    a_id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    d_id = db.Column(db.Integer, db.ForeignKey('drive.dr_id'), nullable=False)
    status = db.Column(db.Text)

    __table_args__ = (
        db.UniqueConstraint('uid', 'd_id', name='unique_user_drive'),
    )

class Role(db.Model):
    __tablename__ = 'role'

    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(120), nullable=False)

with app.app_context():
    db.create_all()

def gen_pie_chart():
    profiles = UProfile.query.all()
    if not profiles:
        return None
    df = pd.DataFrame([{'branch': p.branch} for p in profiles])
    counts = df['branch'].value_counts()

    plt.figure(figsize=(6,6))
    plt.title('Distribution of Students by Branch')
    counts.plot.pie(autopct='%1.1f%%')
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf8')


def gen_bar_chart():
    applications = Application.query.all()
    if not applications:
        return None
    df = pd.DataFrame([{'status': a.status} for a in applications])
    counts = df['status'].value_counts()
    plt.figure(figsize=(8,6)) 
    plt.title('Number of Applications by Status')
    counts.plot.bar()
    plt.xticks(rotation=45, ha='right')
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf8')

@app.route('/')
def default():
    return render_template('index.html')

@app.route('/login',methods=['GET','POST'])
def login():
        if request.method=='GET':
            return render_template('login.html')
        if request.method=='POST':
            email=request.form.get('email')
            password=request.form.get('password')
            userexist=User.query.filter_by(email=email).first()
            if userexist==None:
                status=1
                return render_template('login.html',status=status)
            if userexist.role.role_name=='admin' and userexist.password==password:
                session['user_id'] = userexist.id
                return redirect('admin')
            else:
                if userexist.password==password:
                    if userexist.role.role_name=='blacklisted':
                        msg='Your account has been blacklisted. Please contact the administrator for more information.'
                        return render_template('message.html',msg=msg,path='login')
                    else:
                        session['user_id'] = userexist.id    
                        return redirect('Sdashboard')
                else:
                    msg='Incorrect password'
                    return render_template('message.html',msg=msg,path='login')
                
@app.route('/register',methods=['GET','POST'])
def register():
    try:
        if request.method=='GET':
            return render_template('register.html')
        if request.method=='POST':
            name=request.form.get('name')   
            email=request.form.get('email')
            password=request.form.get('password')
            print(email,password)
            new_user=User(name=name,email=email,password=password,role_id=2)
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('login'))
    except Exception as IntegrityError:
        msg='Email already exists. Please use a different email address.'
        return render_template('message.html',msg=msg,path='c_register')
    
@app.route('/c_login',methods=['GET','POST'])
def c_login():
    if request.method=='GET':
        return render_template('c_login.html')
    if request.method=='POST':
        email=request.form.get('email')
        password=request.form.get('password')
        userexist=Company.query.filter_by(c_email=email).first()
        if userexist==None:
            status=1
            return render_template('c_login.html',status=status)
        else:
            if userexist.c_pwd==password:
                if userexist.per==None:
                    return 'Your profile is under review'
                elif userexist.per=='blacklisted':
                    return 'Your account has been blacklisted. Please contact the administrator for more information.'
                else:
                    session['c_id'] = userexist.c_id
                    return redirect('Cdashboard')
            else:
                return 'Incorrect password'
    
@app.route('/c_register',methods=['GET','POST'])
def c_register():
    if request.method=='GET':
        return render_template('c_register.html')
    if request.method=='POST':
        try:
            c_name=request.form.get('c_name')   
            email=request.form.get('email')
            password=request.form.get('password')
            print(email,password)
            new_company=Company(c_name=c_name,c_email=email,c_pwd=password)
            db.session.add(new_company)
            db.session.commit()
            return redirect(url_for('c_login'))
        except Exception as IntegrityError:
            msg='Email already exists. Please use a different email address.'
            return render_template('message.html',msg=msg,path='c_register')

@app.route('/Sdashboard/update_profile',methods=['GET','POST'])
def update_profile():
    id=session["user_id"]
    if request.method=='GET':
        user=User.query.filter_by(id=id).first()
        return render_template('update.html',userdetails=user)
    if request.method=='POST':
        sem=request.form.get('sem')
        branch=request.form.get('branch')
        cgpa=request.form.get('cgpa')
        file = request.files.get('resume')
        if not file or file.filename == '':
            msg="No file selected"
            return render_template('message.html',msg=msg,path='update_profile')
        if '.' not in file.filename:
            msg="Invalid file"
            return render_template('message.html',msg=msg,path='Sdashboard')
        ext = file.filename.rsplit('.', 1)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            msg="File type not allowed"
            return render_template('message.html',msg=msg,path='Sdashboard')
        filename = f"{id}_resume.{ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        user_profile=UProfile.query.filter_by(uid=id).first()
        if user_profile:
            user_profile.sem=sem
            user_profile.branch=branch
            user_profile.cgpa=cgpa
            user_profile.resume=filename
        else:
            user_profile=UProfile(uid=id,sem=sem,branch=branch,cgpa=cgpa,resume=filename)
            db.session.add(user_profile)
        db.session.commit()
        msg='User profile updated successfully'
        return render_template('message.html',msg=msg,path='Sdashboard')

@app.route('/Sdashboard')
def Sdashboard():
    id=session["user_id"]
    userdetails=User.query.filter_by(id=int(id)).first()
    companies=Company.query.filter_by(per='approved').all()
    application=Application.query.filter_by(uid=id).all()
    return render_template('s_dashboard.html', userdetails=userdetails, companies=companies,applications=application)

@app.route('/Sdashboard/history')
def history():
    id=session["user_id"]
    userdetails=User.query.filter_by(id=int(id)).first()
    application=Application.query.filter(Application.uid==id, Application.status!='applied').all()
    return render_template('history.html', userdetails=userdetails, applications=application)

@app.route('/Sdashboard/drives/<int:c_id>',methods=['GET'])
def drives(c_id):
    id=session["user_id"]
    user=User.query.filter_by(id=id).first()
    print(user.profile)
    company=Company.query.filter_by(c_id=c_id).first()
    drives=Drive.query.filter(Drive.c_id==c_id,(Drive.status!='completed') | ( Drive.status==None)).all()
    userapp=Application.query.filter_by(uid=id).all()
    applied_drives=[app.drive for app in userapp]
    drives=[drive for drive in drives if drive not in applied_drives]
    return render_template('drives.html',drives=drives,company=company,id=id,user=user)

@app.route('/Sdashboard/drives/apply/<int:dr_id>',methods=['GET','POST'])
def apply(dr_id):
    uid=session["user_id"]
    drive=Drive.query.filter_by(dr_id=dr_id).first()
    user=UProfile.query.filter_by(uid=uid).first()
    if request.method=='GET':
        drives=Drive.query.filter_by(dr_id=dr_id).first()
        return render_template('apply.html',uid=uid,drive=drives)
    if request.method=='POST':
        if user==None:
            msg="Please update your profile before applying for drives"
            return render_template('message.html',msg=msg,path='Sdashboard')
        application=Application(uid=uid,d_id=dr_id,status='applied')
        db.session.add(application)
        db.session.commit()
        msg='Applied successfully'
        return render_template('message.html',msg=msg,path='Sdashboard')

@app.route('/admin',methods=['GET','POST'])
def admin():
    if "user_id" not in session and "user_id"!=1:
        return redirect(url_for("login"))
    pie_chart = gen_pie_chart()
    bar_chart = gen_bar_chart()
    companies=Company.query.filter_by(per='approved').all()
    students=User.query.filter_by(role_id=2).all()
    c_applications=Company.query.filter_by(per=None).all()
    alldrives=Drive.query.join(Company).filter(Drive.status==None,Company.per=='approved').all()
    s_applications=Application.query.join(Drive).join(Company).filter(Application.status=='applied',Company.per=='approved').all()
    if request.method=='GET':
        return render_template('a_dashboard.html',companies=companies,students=students,c_applications=c_applications,alldrives=alldrives,s_applications=s_applications,pie_chart=pie_chart,bar_chart=bar_chart)
    if request.method=='POST':
        drive_id=request.form.get('drive_id')
        drive=Drive.query.filter_by(dr_id=drive_id).first()
        drive.status='completed'
        for application in drive.applications:
            if application.status=='applied':
                application.status='rejected'
        db.session.commit()
        msg="Drive marked as complete successfully"
        return render_template('message.html',msg=msg,path='admin')

@app.route('/searchresult',methods=['POST'])
def searchresult():
    if "user_id" not in session and "user_id"!=1:
        return redirect(url_for("login"))
    query=request.form.get('query')
    companies=Company.query.filter(Company.c_name.ilike(f'%{query}%'),Company.per=='approved').all()
    students=User.query.filter(User.name.ilike(f'%{query}%'),User.role_id==2).all()
    return render_template('search_result.html',companies=companies,students=students,query=query)

@app.route('/admin/approve_company/<int:c_id>',methods=['POST'])
def approve_company(c_id):
    if "user_id" not in session and "user_id"!=1:
        return redirect(url_for("login"))
    company=Company.query.filter_by(c_id=c_id).first()
    company.per='approved'
    db.session.commit()
    msg='Company approved successfully'
    return render_template('message.html',msg=msg,path='admin')

@app.route('/admin/blacklist_company/<int:c_id>',methods=['POST'])
def blacklist_company(c_id):
    if "user_id" not in session and "user_id"!=1:
        return redirect(url_for("login"))
    company=Company.query.filter_by(c_id=c_id).first()
    company.per='blacklisted'
    db.session.commit()
    msg='Company blacklisted successfully'
    return render_template('message.html',msg=msg,path='admin')

@app.route('/admin/blacklist_student/<int:id>',methods=['POST'])
def blacklist_student(id):
    if session["user_id"]!=1:
        return redirect(url_for("login"))
    student=User.query.filter_by(id=id).first()
    student.role_id=3
    db.session.commit()
    msg='Student blacklisted successfully'
    return render_template('message.html',msg=msg,path='admin')

@app.route('/admin/view_drive/<int:dr_id>',methods=['GET'])
def view_drive(dr_id):
    if session["user_id"]!=1:
        return redirect(url_for("login"))
    drives=Drive.query.filter_by(dr_id=dr_id).first()
    return render_template('view_drive.html',drive=drives)

@app.route('/admin/view_applications/<int:app_id>',methods=['GET'])
def view_applications(app_id):
    if session["user_id"]!=1:
        return redirect(url_for("login"))
    application=Application.query.filter_by(a_id=app_id).first()
    return render_template('view_app.html',application=application)

@app.route('/Cdashboard',methods=['GET','POST'])
def Cdashboard():
    id=session["c_id"]
    company=Company.query.filter_by(c_id=id).first()
    drives=Drive.query.filter(Drive.c_id==id,Drive.status==None).all()
    cl_drives=Drive.query.filter_by(c_id=id,status="completed").all()
    if request.method=='GET':
        return render_template('c_dashboard.html',company=company,drives=drives,closed_drives=cl_drives)
    if request.method=='POST':
        drive_id=request.form.get('drive_id')
        drive=Drive.query.filter_by(dr_id=drive_id).first()
        drive.status='completed'
        for application in drive.applications:
            if application.status=='applied':
                application.status='rejected'
        db.session.commit()
        msg="Drive marked as complete successfully"
        return render_template('message.html',msg=msg,path='Cdashboard')

@app.route('/candidates/<int:dr_id>',methods=['GET'])
def candidates(dr_id):
    c_id=session["c_id"]
    drive=Drive.query.filter_by(dr_id=dr_id).first()
    selected=Application.query.filter(Application.d_id==dr_id,Application.status=='shortlisted').all()
    waiting=Application.query.filter(Application.d_id==dr_id,Application.status=='waiting').all()
    return render_template('candidates.html',selected=selected,waiting=waiting,drive=drive)

@app.route('/Update_app/<int:dr_id>')
def update_app(dr_id):
    c_id=session["c_id"]
    drive=Drive.query.filter_by(dr_id=dr_id).first()
    application=Application.query.filter(Application.d_id==dr_id,Application.status=='applied').all()
    return render_template('update_app.html',applications=application,drive=drive)

@app.route('/S_app/<int:a_id>',methods=['GET','POST'])
def s_app(a_id):
    c_id=session["c_id"]
    if request.method=='GET':
        application=Application.query.filter_by(a_id=a_id).first()
        return render_template('s_app.html',application=application)
    else:
        status=request.form.get('status')
        application=Application.query.filter_by(a_id=a_id).first()
        application.status=status
        db.session.commit()
        msg="Application status updated successfully"
        return render_template('message.html',msg=msg,actual_path=f'/Update_app/{application.d_id}')

@app.route('/company_profile',methods=['GET','POST'])
def company_profile():
    id=session["c_id"]
    if request.method=='GET':
        return render_template('c_profile.html',c_id=id)
    else:
        logo=request.files.get('logo')
        if not logo or logo.filename == '':
            msg="No file selected"
            return render_template('message.html',msg=msg,path='company_profile')
        if '.' not in logo.filename:
            msg="Invalid file"
            return render_template('message.html',msg=msg,path='company_profile')
        ext = logo.filename.rsplit('.', 1)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            msg="File type not allowed"
            return render_template('message.html',msg=msg,path='company_profile')
        filename = f"{id}_logo.{ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        logo.save(file_path)
        overview=request.form.get('overview')
        c_profile=CProfile(c_id=id,logo=filename,overview=overview)
        db.session.add(c_profile)
        db.session.commit()
        msg="Company profile created successfully"
        return render_template('message.html',msg=msg,path='Cdashboard')

@app.route('/create_drive',methods=['GET','POST'])
def create_dr():
    id=session["c_id"]
    if request.method=='GET':
        if not CProfile.query.filter_by(c_id=id).first():
            msg="create company profile first"
            return render_template('message.html',msg=msg,path='Cdashboard')
        return render_template('create_dr.html',c_id=id)
    else:
        #print(id)
        drives=Drive.query.filter_by(c_id=id).all()
        name=request.form.get('name')
        if name in [drive.dr_name for drive in drives]:
            msg="Drive name already exists. Please choose a different name."
            return render_template('message.html',msg=msg,path='create_dr')
        title=request.form.get('title')
        des=request.form.get('des')
        min_cgpa=request.form.get('min_cgpa')
        deadline=request.form.get('deadline')
        drive=Drive(dr_name=name,title=title,desc=des,min_cgpa=min_cgpa,deadline=deadline,c_id=id)
        db.session.add(drive)
        db.session.commit()
        msg="Drive created successfully"
        return render_template('message.html',msg=msg,path='Cdashboard')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('c_id', None)
    return redirect(url_for('default'))

if __name__ == '__main__':    
    app.run(debug=True)
