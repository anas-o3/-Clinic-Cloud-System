from flask import Flask, render_template, request, redirect
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# 1. إعداد الاتصال بـ Firebase
cred = credentials.Certificate("key.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# 2. الصفحة الرئيسية (عرض النموذج)
@app.route('/')
def home():
    patients_ref = db.collection('patients').stream()
    patients_list = []
    for p in patients_ref:
        patient_data = p.to_dict()
        patient_data['id'] = p.id  # إضافة المعرف الخاص بالوثيقة
        patients_list.append(patient_data)
    
    return render_template('index.html', patients=patients_list)
# 3. استقبال البيانات وإرسالها للسحابة
@app.route('/add_patient', methods=['POST'])
def add_patient():
    name = request.form.get('name')
    age = request.form.get('age')
    condition = request.form.get('condition')
    doctor_name = request.form.get('doctor_name') # استلام اسم الطبيب
    
    db.collection('patients').add({
        'name': name,
        'age': int(age),
        'condition': condition,
        'doctor': doctor_name, # حفظه في Firebase
        'status': 'Registered'
    })
    return redirect('/')
    
    # إرسال البيانات لمجموعة patients في Firestore
    db.collection('patients').add({
        'name': name,
        'age': int(age),
        'condition': condition,
        'status': 'Registered'
    })
    
    return f"<h1>✅ تم تسجيل {name} بنجاح!</h1><br><a href='/'>إضافة مريض آخر</a>"
# 1. عرض صفحة التعديل لبيانات مريض معين
@app.route('/edit_patient/<patient_id>')
def edit_patient(patient_id):
    patient_ref = db.collection('patients').document(patient_id).get()
    return render_template('edit.html', patient=patient_ref.to_dict(), id=patient_id)

# 2. حفظ التعديلات الجديدة في السحابة
@app.route('/update_patient/<patient_id>', methods=['POST'])
def update_patient(patient_id):
    new_name = request.form.get('name')
    new_age = request.form.get('age')
    
    db.collection('patients').document(patient_id).update({
        'name': new_name,
        'age': int(new_age)
    })
    return redirect('/')
@app.route('/delete_patient/<patient_id>')
def delete_patient(patient_id):
    # حذف الوثيقة من Firebase باستخدام الـ ID الخاص بها
    db.collection('patients').document(patient_id).delete()
    return redirect('/')
if __name__ == '__main__':
    app.run(debug=True, port=5000)