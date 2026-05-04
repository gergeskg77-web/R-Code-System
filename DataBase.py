import sqlite3
cont=sqlite3.connect('DataBase.db')
cursor=cont.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Students (
    student_id INTEGER PRIMARY KEY,          -- الرقم التعريفي للطالب
    full_name VARCHAR(30) NOT NULL,          -- الاسم الكامل
    specialization TEXT NOT NULL,            -- القسم
    study_level TEXT NOT NULL,               -- السنة الدراسية
    section INTEGER NOT NULL,                -- السكشن
    password VARCHAR(30) NOT NULL UNIQUE,    -- كلمة المرور
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP -- تاريخ تسجيل الطالب في النظام تلقائياً
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS StudentsPresent (
    id INTEGER PRIMARY KEY AUTOINCREMENT,    -- مفتاح تلقائي فريد
    student_id INTEGER NOT NULL,             -- رقم الطالب
    full_name VARCHAR(30) NOT NULL,          -- اسم الطالب
    section INTEGER NOT NULL,                -- السكشن
    attendance_date DATETIME DEFAULT (DATETIME('now', 'localtime')) -- تسجيل وقت الحضور بتوقيتك المحلي تلقائياً
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Admin (
    Name VARCHAR(30) NOT NULL,                     
    password VARCHAR(30) NOT NULL UNIQUE   
);
""")

cursor.execute("""
INSERT INTO Admin (Name, password) 
VALUES ('Admin', '123###');
""")
cont.commit()
cont.close()