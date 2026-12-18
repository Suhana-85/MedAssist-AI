import os
import datetime
from app import app, db, User, Appointment, DoctorRating, DoctorNote

def add_completed_appointments():
    with app.app_context():
        # Retrieve demo patient accounts
        patients = User.query.filter_by(role='patient').all()
        doctors = User.query.filter_by(role='doctor').all()

        if not patients or not doctors:
            print("No patients or doctors found in DB!")
            return

        print(f"Found {len(patients)} patients and {len(doctors)} doctors.")

        # Ensure demo patient 'patient@test.com' exists
        p_demo = User.query.filter_by(email="patient@test.com").first()
        if not p_demo:
            from werkzeug.security import generate_password_hash
            p_demo = User(
                fullname="Demo Patient",
                email="patient@test.com",
                password_hash=generate_password_hash("Pass123!"),
                role="patient"
            )
            db.session.add(p_demo)
            db.session.commit()
            print("Created default Demo Patient: patient@test.com / Pass123!")

        # Targets to ensure completed appointments exist
        target_patients = [p_demo]
        p_aarav = User.query.filter_by(email="aarav@gmail.com").first()
        if p_aarav:
            target_patients.append(p_aarav)
        
        p_priya = User.query.filter_by(email="priya.patel@gmail.com").first()
        if p_priya:
            target_patients.append(p_priya)

        today = datetime.datetime.now()

        added_count = 0
        for idx, pat in enumerate(target_patients):
            doc = doctors[idx % len(doctors)]
            
            # Check if patient already has an unrated completed appointment
            existing = Appointment.query.filter_by(
                patient_id=pat.id,
                doctor_id=doc.id,
                status="Completed"
            ).first()

            if not existing:
                past_date = (today - datetime.timedelta(days=2 + idx)).strftime("%Y-%m-%d")
                app_record = Appointment(
                    doctor_id=doc.id,
                    patient_id=pat.id,
                    date=past_date,
                    time_slot="10:00 AM - 10:30 AM",
                    status="Completed",
                    notes="General health consultation & follow-up"
                )
                db.session.add(app_record)
                
                # Add a doctor note
                note = DoctorNote(
                    text=f"Completed consultation with patient {pat.fullname}. Vital signs normal.",
                    timestamp=f"{past_date} 10:30 AM",
                    patient_id=pat.id,
                    doctor_id=doc.id
                )
                db.session.add(note)
                added_count += 1
                print(f"Added Completed Appointment for Patient '{pat.fullname}' ({pat.email}) with Dr. '{doc.fullname}'")

        db.session.commit()
        print(f"Successfully processed! {added_count} completed appointments added.")

if __name__ == "__main__":
    add_completed_appointments()
