from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sqlite3, os, uuid, datetime, io, csv

APP_DIR=os.path.dirname(os.path.abspath(__file__))
DB=os.path.join(APP_DIR,"hospital.db")
app=Flask(__name__)
CORS(app)

DEMO_DOCTORS=[
 {"name":"Dr. Anil Kumar","specialty":"General Medicine","qualification":"MBBS, MD","experience":12,"fee":400,"clinic":"Novix Multispeciality Hospital","languages":"English, Hindi, Kannada"},
 {"name":"Dr. Meera Rao","specialty":"Cardiology","qualification":"MBBS, MD, DM","experience":9,"fee":600,"clinic":"Novix Multispeciality Hospital","languages":"English, Kannada, Hindi"},
 {"name":"Dr. Suresh Patil","specialty":"Orthopedics","qualification":"MBBS, MS Ortho","experience":10,"fee":500,"clinic":"Novix Multispeciality Hospital","languages":"English, Kannada"},
 {"name":"Dr. Ravi Shetty","specialty":"Dermatology","qualification":"MBBS, MD Dermatology","experience":8,"fee":450,"clinic":"Novix Multispeciality Hospital","languages":"English, Kannada, Hindi"},
 {"name":"Dr. Priya Nair","specialty":"Pediatrics","qualification":"MBBS, DCH","experience":7,"fee":400,"clinic":"Novix Multispeciality Hospital","languages":"English, Malayalam, Kannada"},
 {"name":"Dr. Kavya Hegde","specialty":"Gynecology","qualification":"MBBS, MS OBG","experience":11,"fee":550,"clinic":"Novix Multispeciality Hospital","languages":"English, Kannada"},
 {"name":"Dr. Farhan Ali","specialty":"ENT","qualification":"MBBS, MS ENT","experience":6,"fee":450,"clinic":"Novix Multispeciality Hospital","languages":"English, Hindi, Kannada"},
 {"name":"Dr. Sneha Joshi","specialty":"Ophthalmology","qualification":"MBBS, MS Ophthalmology","experience":8,"fee":450,"clinic":"Novix Multispeciality Hospital","languages":"English, Hindi"},
 {"name":"Dr. Nisha Rao","specialty":"Dental","qualification":"BDS, MDS","experience":5,"fee":350,"clinic":"Novix Multispeciality Hospital","languages":"English, Kannada"},
 {"name":"Dr. Vivek Menon","specialty":"Neurology","qualification":"MBBS, DM Neurology","experience":13,"fee":700,"clinic":"Novix Multispeciality Hospital","languages":"English, Malayalam"}
]
DEPT_TERMS={
 "Cardiology":["chest pain","heart","palpitation","chest tight","cardio","nenju vali","chest novu"],
 "Orthopedics":["hand pain","arm pain","leg pain","back pain","joint pain","bone","knee pain","wrist","kai novu","kaal novu","shoulder pain","fracture"],
 "Dermatology":["skin","rash","itch","acne","pimple","hair fall","allergy","itching"],
 "Pediatrics":["child","baby","kid","vaccination","infant","paediatric"],
 "Gynecology":["pregnancy","period","menstrual","women","gyne","pregnant"],
 "ENT":["ear","nose","throat","hearing","sinus","sore throat"],
 "Ophthalmology":["eye","vision","eyesight","red eye"],
 "Dental":["tooth","teeth","gum","dental","toothache"],
 "Neurology":["migraine","numbness","seizure","nerve","dizziness","neurology"],
 "General Medicine":["fever","headache","cold","cough","stomach","vomit","weakness","pain","flu","infection","body pain"]
}
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 c=db()
 c.execute("""CREATE TABLE IF NOT EXISTS doctors(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,specialty TEXT,qualification TEXT,experience INTEGER,fee INTEGER,clinic TEXT,languages TEXT,active INTEGER DEFAULT 1)""")
 c.execute("""CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,phone TEXT UNIQUE,age INTEGER,gender TEXT)""")
 c.execute("""CREATE TABLE IF NOT EXISTS appointments(id TEXT PRIMARY KEY,patient_id INTEGER,doctor_id INTEGER,patient_name TEXT,phone TEXT,concern TEXT,date TEXT,time TEXT,fee INTEGER,status TEXT DEFAULT 'Booked',created_at TEXT,UNIQUE(doctor_id,date,time),FOREIGN KEY(patient_id) REFERENCES patients(id),FOREIGN KEY(doctor_id) REFERENCES doctors(id))""")
 c.execute("""CREATE TABLE IF NOT EXISTS consultations(id INTEGER PRIMARY KEY AUTOINCREMENT,appointment_id TEXT,patient_id INTEGER,doctor_id INTEGER,notes TEXT,report TEXT,followup TEXT,created_at TEXT)""")
 c.execute("""CREATE TABLE IF NOT EXISTS invoices(id INTEGER PRIMARY KEY AUTOINCREMENT,appointment_id TEXT UNIQUE,invoice_no TEXT,amount INTEGER,status TEXT,created_at TEXT)""")
 if c.execute("SELECT COUNT(*) FROM doctors").fetchone()[0]==0:
  c.executemany("INSERT INTO doctors(name,specialty,qualification,experience,fee,clinic,languages) VALUES(:name,:specialty,:qualification,:experience,:fee,:clinic,:languages)",DEMO_DOCTORS)
 c.commit(); c.close()
init_db()
def rows(q,args=()):
 c=db(); out=[dict(r) for r in c.execute(q,args).fetchall()]; c.close(); return out
@app.get("/api/health")
def health(): return jsonify({"ok":True,"message":"AI Appointment Booking API is running"})
@app.get("/api/doctors")
def doctors():
 search=request.args.get("q","").lower(); dept=request.args.get("department","")
 data=rows("SELECT * FROM doctors WHERE active=1 ORDER BY specialty,name")
 return jsonify([d for d in data if (not dept or d["specialty"]==dept) and (not search or search in d["name"].lower() or search in d["specialty"].lower())])
@app.post("/api/doctors")
def add_doctor():
 d=request.get_json(force=True)
 required=["name","specialty","qualification","experience","fee","clinic"]
 if any(not d.get(k) for k in required): return jsonify(error="Please complete all required doctor fields"),400
 c=db(); c.execute("INSERT INTO doctors(name,specialty,qualification,experience,fee,clinic,languages) VALUES(?,?,?,?,?,?,?)",(d["name"],d["specialty"],d["qualification"],int(d["experience"]),int(d["fee"]),d["clinic"],d.get("languages","English"))); c.commit(); c.close()
 return jsonify(message="Doctor added"),201
@app.post("/api/recommend")
def recommend():
 data=request.get_json(force=True); concern=str(data.get("concern","")).lower().strip()
 if not concern: return jsonify(error="Enter a health concern"),400
 # Basic multilingual/Romanized fallback; translate terms to English in the matching list.
 translations={"kai novu":"hand pain","kai novu ide":"hand pain","kaal novu":"leg pain","thalai vali":"headache","thala vali":"headache","jwara":"fever","bukhar":"fever","pet dard":"stomach pain","nenju vali":"chest pain","talay novu":"headache"}
 for k,v in translations.items():
  if k in concern: concern += " "+v
 matches=[]
 for dept,terms in DEPT_TERMS.items():
  if any(term in concern for term in terms): matches.append(dept)
 if not matches: matches=["General Medicine"]
 c=db()
 doctors=[]
 for dept in matches:
  doctors += [dict(r) for r in c.execute("SELECT * FROM doctors WHERE active=1 AND specialty=?",(dept,)).fetchall()]
 if not doctors: doctors=[dict(r) for r in c.execute("SELECT * FROM doctors WHERE active=1 AND specialty='General Medicine'").fetchall()]
 c.close()
 emergency=any(x in concern for x in ["severe chest","can't breathe","cannot breathe","breathing difficulty","unconscious","heavy bleeding","severe bleeding"])
 return jsonify({"departments":matches,"doctors":doctors,"emergency":emergency,"notice":"This assistant suggests a department only; it does not diagnose. For emergencies call 112."})
@app.get("/api/slots")
def slots():
 doctor_id=request.args.get("doctor_id"); date=request.args.get("date")
 if not doctor_id or not date: return jsonify(error="doctor_id and date required"),400
 allslots=["09:00 AM","10:00 AM","11:00 AM","12:00 PM","02:00 PM","03:00 PM","04:00 PM"]
 booked={r["time"] for r in rows("SELECT time FROM appointments WHERE doctor_id=? AND date=? AND status='Booked'",(doctor_id,date))}
 return jsonify([s for s in allslots if s not in booked])
@app.post("/api/book")
def book():
 d=request.get_json(force=True)
 for k in ["name","phone","doctor_id","date","time"]:
  if not d.get(k): return jsonify(error=f"Missing {k}"),400
 try: datetime.date.fromisoformat(d["date"])
 except: return jsonify(error="Invalid date"),400
 if d["date"]<datetime.date.today().isoformat(): return jsonify(error="Please select today or a future date"),400
 c=db()
 try:
  p=c.execute("SELECT id FROM patients WHERE phone=?",(d["phone"],)).fetchone()
  if p: patient_id=p["id"]; c.execute("UPDATE patients SET name=?,age=?,gender=? WHERE id=?",(d["name"],d.get("age"),d.get("gender",""),patient_id))
  else:
   cur=c.execute("INSERT INTO patients(name,phone,age,gender) VALUES(?,?,?,?)",(d["name"],d["phone"],d.get("age"),d.get("gender",""))); patient_id=cur.lastrowid
  doc=c.execute("SELECT * FROM doctors WHERE id=? AND active=1",(d["doctor_id"],)).fetchone()
  if not doc: c.rollback(); c.close(); return jsonify(error="Doctor not found"),404
  appt="NOV-"+uuid.uuid4().hex[:8].upper()
  c.execute("INSERT INTO appointments(id,patient_id,doctor_id,patient_name,phone,concern,date,time,fee,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",(appt,patient_id,doc["id"],d["name"],d["phone"],d.get("concern",""),d["date"],d["time"],doc["fee"],"Booked",datetime.datetime.now().isoformat(timespec="seconds")))
  invoice="INV-"+uuid.uuid4().hex[:8].upper()
  c.execute("INSERT INTO invoices(appointment_id,invoice_no,amount,status,created_at) VALUES(?,?,?,?,?)",(appt,invoice,doc["fee"],"Unpaid",datetime.datetime.now().isoformat(timespec="seconds")))
  c.commit()
  result={"appointment_id":appt,"invoice_no":invoice,"patient_id":patient_id,"doctor":doc["name"],"fee":doc["fee"],"date":d["date"],"time":d["time"]}
 except sqlite3.IntegrityError:
  c.rollback(); c.close(); return jsonify(error="That time slot was just booked. Please choose another slot."),409
 c.close(); return jsonify(result),201
@app.get("/api/patient")
def patient():
 phone=request.args.get("phone","").strip()
 if not phone: return jsonify(error="Enter patient phone"),400
 p=rows("SELECT * FROM patients WHERE phone=?",(phone,))
 if not p: return jsonify(error="Patient not found"),404
 pid=p[0]["id"]
 appts=rows("""SELECT a.*,d.name doctor,d.specialty,i.invoice_no,i.amount invoice_amount,i.status payment_status FROM appointments a JOIN doctors d ON d.id=a.doctor_id LEFT JOIN invoices i ON i.appointment_id=a.id WHERE a.patient_id=? ORDER BY a.date DESC,a.time DESC""",(pid,))
 consult=rows("SELECT c.*,d.name doctor FROM consultations c JOIN doctors d ON d.id=c.doctor_id WHERE c.patient_id=? ORDER BY c.created_at DESC",(pid,))
 return jsonify({"patient":p[0],"appointments":appts,"consultations":consult})
@app.post("/api/consultations")
def save_consultation():
 d=request.get_json(force=True)
 if not all(d.get(k) for k in ["appointment_id","notes"]): return jsonify(error="Appointment ID and notes are required"),400
 a=rows("SELECT * FROM appointments WHERE id=?",(d["appointment_id"],))
 if not a: return jsonify(error="Appointment not found"),404
 a=a[0]
 c=db(); c.execute("INSERT INTO consultations(appointment_id,patient_id,doctor_id,notes,report,followup,created_at) VALUES(?,?,?,?,?,?,?)",(a["id"],a["patient_id"],a["doctor_id"],d["notes"],d.get("report",""),d.get("followup",""),datetime.datetime.now().isoformat(timespec="seconds"))); c.commit(); c.close()
 return jsonify(message="Consultation saved")
@app.get("/api/doctor/appointments")
def doctor_appointments():
 doctor_id=request.args.get("doctor_id")
 if not doctor_id: return jsonify(error="doctor_id required"),400
 return jsonify(rows("""SELECT a.*,p.age,p.gender,d.name doctor FROM appointments a JOIN patients p ON p.id=a.patient_id JOIN doctors d ON d.id=a.doctor_id WHERE a.doctor_id=? ORDER BY a.date DESC,a.time""",(doctor_id,)))
@app.get("/api/invoice/<appointment_id>")
def invoice(appointment_id):
 data=rows("""SELECT i.*,a.patient_name,a.phone,a.date,a.time,d.name doctor,d.specialty,d.clinic FROM invoices i JOIN appointments a ON a.id=i.appointment_id JOIN doctors d ON d.id=a.doctor_id WHERE a.id=?""",(appointment_id,))
 if not data: return jsonify(error="Invoice not found"),404
 return jsonify(data[0])
@app.get("/api/departments")
def departments(): return jsonify(sorted(set(d["specialty"] for d in rows("SELECT specialty FROM doctors WHERE active=1"))))
@app.get("/api/admin/summary")
def summary():
 return jsonify({"doctors":rows("SELECT COUNT(*) n FROM doctors")[0]["n"],"appointments":rows("SELECT COUNT(*) n FROM appointments")[0]["n"],"patients":rows("SELECT COUNT(*) n FROM patients")[0]["n"],"invoices":rows("SELECT COUNT(*) n FROM invoices")[0]["n"]})
if __name__=="__main__":
 print("AI Appointment Booking API running at http://127.0.0.1:5000")
 app.run(debug=True,port=5000)
