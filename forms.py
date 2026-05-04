from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField,SearchField
from wtforms.validators import DataRequired, Length, NumberRange, EqualTo

class StudentRegistration(FlaskForm):
    
    FullName = StringField(label='الاسم الكامل', validators=[DataRequired(), Length(min=9, max=30)])
    
    Specialization = SelectField(label='القسم', choices=[
        ('it', 'تكنولوجيا المعلومات'),
        ('Electricity transfer distribution checks', 'شيكات نقل وتزيع الكهرباء'),
        ('Prepare it','اجهزه')
    ], validators=[DataRequired()])
    
    # السنة الدراسية
    Level = SelectField(label='السنة الدراسية', choices=[
        ('1', 'أولى'),
        ('2', 'ثانية'),
        ('3', 'ثالثة'),
        ('4', 'رابعة')
    ], validators=[DataRequired()])
    
  
    Section = IntegerField(label='السكشن', validators=[DataRequired(), NumberRange(min=1, max=9)])
    
  
    ID = IntegerField(label='الـ ID الخاص بك', validators=[DataRequired(), NumberRange(min=1111111, max=9999999)])
    
    Password = PasswordField(label='كلمة المرور', validators=[DataRequired(), Length(min=6, max=30)])
    confim_Password = PasswordField(label='تأكيد كلمة المرور', validators=[DataRequired(), EqualTo('Password')])
    
    SinUP = SubmitField(label='إنشاء الحساب الآن')

class StudentLogin(FlaskForm):
    # استخدمت FallName بحرف a كما في صورتك لتجنب الأخطاء
    FallName = StringField(label='الاسم الكامل', validators=[DataRequired(), Length(min=9, max=30)])
    Password = PasswordField(label='كلمة المرور', validators=[DataRequired(), Length(min=6, max=30)])
    Login = SubmitField(label='تسجيل الدخول') 


class Admin_Login(FlaskForm):
    # استخدمت FallName بحرف a كما في صورتك لتجنب الأخطاء
    Name = StringField(label='اسم المستخدم', validators=[DataRequired(), Length(min=5, max=30)])
    Password = PasswordField(label='كلمة المرور', validators=[DataRequired(), Length(min=6, max=30)])
    Login = SubmitField(label='تسجيل الدخول')

class Search (FlaskForm):
    search=SearchField(label="search",validators=[DataRequired(), Length(min=5, max=30)])
    submit = SubmitField(label='تسجيل حضور')

