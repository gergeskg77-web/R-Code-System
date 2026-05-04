from flask import Flask,render_template ,url_for,redirect,flash,request,session
from forms import StudentRegistration ,StudentLogin,Admin_Login,Search
import sqlite3


app=Flask(__name__)
app.config['SECRET_KEY']='06833b51eedbd066314663e21c6cdccd'

def get_db_connection():
     conn = sqlite3.connect('DataBase.db',timeout=20)
     conn.row_factory = sqlite3.Row
     return conn



@app.route("/index")
def index():
    return render_template('index.html')




@app.route("/student-registration", methods=['GET', 'POST'])
def StudentRegist():
    form = StudentRegistration()
    
    if form.validate_on_submit():
        conn =get_db_connection()

        
        try:
            # اختصار: شيلنا أسماء العواميد لأننا بنبعت كل القيم بالترتيب
          
            
            conn.execute("""INSERT INTO Students (student_id, full_name, specialization, study_level, section, password) 
                          VALUES (?, ?, ?, ?, ?, ?)""", 
                          (form.ID.data, form.FullName.data, form.Specialization.data, form.Level.data, form.Section.data, form.Password.data))
            
            conn.commit()
            conn.close()
            return redirect(url_for('Student_Login'))
            
        except sqlite3.IntegrityError:
            conn.close()
           
                
    return render_template('student-registration.html', form=form)


@app.route("/StudentLogin", methods=['GET', 'POST'])
def Student_Login():
    form = StudentLogin()
    if form.validate_on_submit():
        conn = get_db_connection()
        
        user = conn.execute("SELECT * FROM Students WHERE full_name = ? AND password = ?", 
                           (form.FallName.data, form.Password.data)).fetchone()
        
        conn.close() 
        
        if user:
            session['student_id'] = user['student_id']
            return redirect(url_for('StudentDashboard'))
        else:
            flash("اسم المستخدم أو كلمة المرور غير صحيحة")
            return redirect(url_for('Student_Login'))

    return render_template('student-login.html', form=form)




@app.route("/StudentDashboard", methods=['GET', 'POST'])
def StudentDashboard():
    if 'student_id' not in session:
        return redirect(url_for('Student_Login'))

    student_id = session['student_id']
    conn = get_db_connection()
    
    # جلب بيانات الطالب من جدول الطلاب الأساسي
    user = conn.execute('SELECT * FROM Students WHERE student_id = ?', (student_id,)).fetchone()
    
    # حساب عدد مرات ظهور الطالب في جدول الحاضرين (StudentsPresent)
    attendance_query = conn.execute('SELECT COUNT(*) FROM StudentsPresent WHERE student_id = ?', (student_id,)).fetchone()
    attendance_count = attendance_query[0] if attendance_query else 0
    
    # حساب النسبة (نفترض مثلاً أن إجمالي المحاضرات 10 محاضرات)
    total_lectures = 10 
    attendance_pct = int((attendance_count / total_lectures) * 100) if total_lectures > 0 else 0

    conn.close()

    if user:
        user_data = {
            'fullName': user['full_name'],
            'studentId': user['student_id'],
            'study_level': user['study_level'],
            'section': user['section'],
            'specialization': user['specialization'],
            'lastLogin': user['created_at'],
            'attendanceCount': attendance_count, # العدد الفعلي من الداتابيز
            'attendancePct': attendance_pct      # النسبة المئوية
        }
        return render_template('StudentDashboard.html', user=user_data)

    return redirect(url_for('Student_Login'))


@app.route("/attendance", methods=['GET', 'POST'])
def attendance():
    conn = get_db_connection()
    form = Search()
    
    # الكود سينفذ فقط عند الضغط على زر أو إرسال بيانات من الكاميرا
    if form.validate_on_submit():
        student_id = form.search.data
        
        # 1. البحث عن الطالب في جدول الطلاب الأساسي
        Sstudent = conn.execute("SELECT * FROM Students WHERE student_id = ?", (student_id,)).fetchone()
        
        if Sstudent:
            # 2. التحقق إذا كان الطالب مسجل حضور مسبقاً اليوم
            already_present = conn.execute(
                "SELECT * FROM StudentsPresent WHERE student_id = ? AND date(attendance_date) = date('now')",
                (student_id,)
            ).fetchone()
            
            if already_present:
                flash("!هذا الطالب مسجل حضور بالفعل", "warning")
            else:
                # 3. تسجيل الحضور بنجاح
                conn.execute(
                    "INSERT INTO StudentsPresent (student_id, full_name, section) VALUES (?, ?, ?)",
                    (Sstudent['student_id'], Sstudent['full_name'], Sstudent['section'])
                )
                conn.commit()
                flash(f"تم تسجيل حضور {Sstudent['full_name']} بنجاح", "success")
        else:
            # 4. الطالب غير موجود
            flash("عفواً، لم يتم العثور على هذا الطالب في النظام", "danger")

    # جلب القائمة المحدثة (خارج شرط الـ IF لتعمل في كل الحالات)
    attendance_list = conn.execute("SELECT * FROM StudentsPresent WHERE date(attendance_date) = date('now')").fetchall()
    conn.close()
    return render_template("attendance.html", form=form, students=attendance_list)



@app.route("/delete_attendance/<int:student_id>", methods=['POST'])
def delete_attendance(student_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM StudentsPresent WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()
    flash(f"تم حذف سجل الحضور بنجاح", "warning")
    return redirect(url_for('attendance'))


@app.route("/clear_all_attendance", methods=['POST'])
def clear_all_attendance():
    conn = get_db_connection()
    conn.execute("DELETE FROM StudentsPresent") # حذف كل السجلات من الجدول
    conn.commit()
    conn.close()
    flash("تم مسح سجل الحضور بالكامل بنجاح", "danger")
    return redirect(url_for('attendance'))



@app.route("/AdminLogin", methods=['GET', 'POST'])
def AdminLogin():
    form = Admin_Login()
    if form.validate_on_submit():
        conn = get_db_connection()

        admin = conn.execute("SELECT * FROM Admin WHERE Name = ? AND password = ?", 
                     (form.Name.data, form.Password.data)).fetchone()
         

        if admin:
            # إذا وجد تطابق، يتم التوجيه لوحة التحكم
            return redirect(url_for('AdminDashboard'))
        else:
            # إذا لم يوجد تطابق، يمكنك إظهار رسالة خطأ (اختياري)
            flash("خطأ في اسم المستخدم أو كلمة المرور")
            return redirect(url_for('AdminLogin'))

    return render_template('AdminLogin.html', form=form)


@app.route("/AdminDashboard", methods=['GET', 'POST'])
def AdminDashboard():
    db = get_db_connection()
    cursor = db.cursor()

    # جلب الطلاب المسجلين
    cursor.execute("SELECT * FROM Students")
    students = cursor.fetchall()

    # جلب حضور الطلاب
    cursor.execute("SELECT * FROM StudentsPresent")
    studentsP = cursor.fetchall()

    # إغلاق الكيرسر والاتصال بعد جلب كل البيانات
    cursor.close()
    db.close() 

    return render_template('AdminDashboard.html', students=students, studentsP=studentsP)

# تأكد أن هذا الكود موجود مرة واحدة فقط بأسماء مختلفة
@app.route("/DeleteAttendance/<int:id>", methods=['GET', 'POST']) # تأكد من إضافة methods هنا
def DeleteAttendance(id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM StudentsPresent WHERE id = ?", (id,))
    db.commit()
    db.close()
    return redirect(url_for('AdminDashboard'))

@app.route("/clear_attendance", methods=['GET', 'POST'])
def clear_attendance(): # تأكد أن هذا الاسم مختلف أيضاً
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM StudentsPresent")
    db.commit()
    db.close()
    return redirect(url_for('AdminDashboard'))




if __name__=="__main__":
    app.run(debug=True)

