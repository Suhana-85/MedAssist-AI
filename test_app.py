import pytest
from app import app, db

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

def test_home_page_loads(client):
    """Test that the public landing page loads successfully."""
    rv = client.get('/')
    assert rv.status_code == 200
    assert b'Your AI-Powered Personal Healthcare Assistant' in rv.data

def test_auth_page_loads(client):
    """Test that the auth page loads successfully."""
    rv = client.get('/auth')
    assert rv.status_code == 200
    assert b'MedAssist' in rv.data
    assert b'Welcome Back' in rv.data

def test_dashboard_redirects_unauthenticated(client):
    """Test that an unauthenticated user is redirected to the login page."""
    rv = client.get('/dashboard')
    assert rv.status_code == 302 # Redirect to login

def test_mock_symptom_prediction_returns_valid_json(client):
    """Test the NLP symptom prediction API returns a valid structure."""
    rv = client.post('/api/predict_symptoms', json={'symptoms': 'severe headache'})
    assert rv.status_code == 200
    assert rv.is_json
    data = rv.get_json()
    assert 'disease' in data
    assert 'description' in data
    assert 'precaution' in data

def test_new_routes_redirect_unauthenticated(client):
    """Test that all new templates redirect to auth if not logged in."""
    for route in ['/appointments', '/bmi', '/hospitals', '/medication', '/analytics', '/care_plan', '/diet_tracker', '/prescription_scanner', '/exercise_tracker']:
        rv = client.get(route)
        assert rv.status_code == 302

def test_book_and_cancel_appointment(client):
    """Test booking an appointment, checking its state, and canceling it."""
    from app import User, Appointment
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        # Setup doctor and patient users in DB
        patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
        doctor = User(fullname="Test Doctor", email="doctor@test.com", password_hash=generate_password_hash("Pass123!"), role="doctor", city="Ballari (Bellary)")
        db.session.add(patient)
        db.session.add(doctor)
        db.session.commit()
        doctor_id = doctor.id

    # Authenticate as patient using session transaction
    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    # Book the slot
    rv = client.post('/api/book_appointment', json={
        'doctor_id': doctor_id,
        'date': '2026-06-01',
        'time_slot': '09:00 AM - 09:30 AM',
        'notes': 'Checking routine health status.'
    })
    assert rv.status_code == 200
    assert rv.is_json
    data = rv.get_json()
    assert data['success'] is True
    app_id = data['appointment_id']

    # Confirm it is stored in the database correctly
    with app.app_context():
        appt = Appointment.query.get(app_id)
        assert appt is not None
        assert appt.status == 'Scheduled'
        assert appt.notes == 'Checking routine health status.'

    # Cancel the booked slot
    rv = client.post('/api/cancel_appointment', json={
        'appointment_id': app_id
    })
    assert rv.status_code == 200
    assert rv.is_json
    assert rv.get_json()['success'] is True

    # Confirm status updated to Cancelled
    with app.app_context():
        appt = Appointment.query.get(app_id)
        assert appt.status == 'Cancelled'

def test_doctor_schedule_appointment(client):
    """Test that a doctor can schedule an appointment for a patient directly."""
    from app import User, Appointment
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User(fullname="Test Patient 2", email="patient2@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
        doctor = User(fullname="Test Doctor 2", email="doctor2@test.com", password_hash=generate_password_hash("Pass123!"), role="doctor", city="Ballari (Bellary)")
        db.session.add(patient)
        db.session.add(doctor)
        db.session.commit()
        patient_id = patient.id
        doctor_id = doctor.id

    # Authenticate as doctor
    with client.session_transaction() as sess:
        sess['user'] = 'doctor2@test.com'
        sess['fullname'] = 'Test Doctor 2'
        sess['role'] = 'doctor'

    # Book the slot for the patient
    rv = client.post('/api/book_appointment', json={
        'patient_id': patient_id,
        'date': '2026-06-02',
        'time_slot': '10:00 AM - 10:30 AM',
        'notes': 'Doctor initiated checkup.'
    })
    assert rv.status_code == 200
    assert rv.is_json
    data = rv.get_json()
    assert data['success'] is True
    app_id = data['appointment_id']

    # Confirm it is stored in the database correctly
    with app.app_context():
        appt = Appointment.query.get(app_id)
        assert appt is not None
        assert appt.patient_id == patient_id
        assert appt.doctor_id == doctor_id
        assert appt.status == 'Scheduled'
        assert appt.notes == 'Doctor initiated checkup.'

def test_medication_reminders(client):
    """Test medication logs addition, status toggling, and deletion."""
    from app import User, Medicine
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        # Check or insert patient user
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    # Authenticate as patient
    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    # Add medication schedule
    rv = client.post('/api/add_medicine', json={
        'name': 'Aspirin Cardio',
        'dosage': '100mg',
        'frequency': 'Once daily',
        'time': '08:00'
    })
    assert rv.status_code == 200
    assert rv.is_json
    data = rv.get_json()
    assert data['success'] is True
    med_id = data['id']

    # Toggle taken status (Unchecked -> Checked)
    rv = client.post('/api/toggle_medicine', json={'id': med_id})
    assert rv.status_code == 200
    assert rv.is_json
    assert rv.get_json()['is_taken'] is True

    # Remove medication from schedules log
    rv = client.post('/api/delete_medicine', json={'id': med_id})
    assert rv.status_code == 200
    assert rv.is_json
    assert rv.get_json()['success'] is True


def test_save_vitals_and_user_stats(client):
    """Test saving vitals telemetry and retrieving history trend data."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    # Save vitals
    rv = client.post('/api/save_vitals', json={'heart_rate': 72, 'temperature': 98.6})
    assert rv.status_code == 200
    assert rv.get_json()['success'] is True

    # Retrieve user stats
    rv = client.get('/api/user_stats')
    assert rv.status_code == 200
    assert rv.is_json
    data = rv.get_json()
    assert data['has_data'] is True
    assert 72 in data['hr_data']
    assert 98.6 in data['temp_data']


def test_prescription_issuing_and_retrieval(client):
    """Test doctor issuing a prescription and patient retrieving it."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            
        doctor = User.query.filter_by(email="doctor@test.com").first()
        if not doctor:
            doctor = User(fullname="Test Doctor", email="doctor@test.com", password_hash=generate_password_hash("Pass123!"), role="doctor", city="Ballari (Bellary)")
            db.session.add(doctor)
            
        db.session.commit()
        patient_id = patient.id

    # Try issuing as patient (should fail)
    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.post('/api/add_prescription', json={
        'patient_id': patient_id,
        'medicine_name': 'Metformin 500mg',
        'dosage': 'Once daily'
    })
    assert rv.status_code == 401

    # Issue as doctor (should succeed)
    with client.session_transaction() as sess:
        sess['user'] = 'doctor@test.com'
        sess['fullname'] = 'Test Doctor'
        sess['role'] = 'doctor'

    rv = client.post('/api/add_prescription', json={
        'patient_id': patient_id,
        'medicine_name': 'Metformin 500mg',
        'dosage': 'Once daily',
        'instructions': 'Take with dinner'
    })
    assert rv.status_code == 200
    assert rv.get_json()['success'] is True

    # Retrieve as patient (should succeed)
    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.get('/api/get_prescriptions')
    assert rv.status_code == 200
    prescriptions = rv.get_json()
    assert len(prescriptions) > 0
    assert prescriptions[0]['medicine_name'] == 'Metformin 500mg'
    assert prescriptions[0]['dosage'] == 'Once daily'
    assert 'Test Doctor' in prescriptions[0]['doctor_name']


def test_emergency_alert_vitals_trigger(client):
    """Test that requesting hardware data with trigger_emergency=true registers an alert."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    # Request hardware data with emergency flag
    rv = client.get('/api/get_hardware_data?trigger_emergency=true')
    assert rv.status_code == 200
    data = rv.get_json()
    assert data['heart_rate'] == 120
    assert data['temperature'] == 102.5

    # Check history logs for the registered emergency alert
    from app import History
    with app.app_context():
        logs = History.query.filter(History.title.like('%EMERGENCY%')).all()
        assert len(logs) > 0


def test_simulated_vitals_states(client):
    """Test get_hardware_data simulation modes (normal, high_hr, high_temp)."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    # Test sim=normal
    rv = client.get('/api/get_hardware_data?sim=normal')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 71 <= data['heart_rate'] <= 78
    assert 97.8 <= data['temperature'] <= 98.4

    # Test sim=high_hr
    rv = client.get('/api/get_hardware_data?sim=high_hr')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 112 <= data['heart_rate'] <= 126
    
    # Test sim=high_temp
    rv = client.get('/api/get_hardware_data?sim=high_temp')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 102.1 <= data['temperature'] <= 102.9


def test_visual_skin_detector_api(client):
    """Test that the Visual Skin Detector API returns a valid analysis report."""
    import io
    # Create a mock image in memory
    data = dict(
        image=(io.BytesIO(b"dummy image bytes for test"), 'test_lesion.jpg')
    )
    rv = client.post('/api/predict_visual', data=data, content_type='multipart/form-data')
    assert rv.status_code == 200
    assert rv.is_json
    response_data = rv.get_json()
    assert 'disease' in response_data
    assert 'confidence' in response_data
    assert 'risk' in response_data
    assert 'precaution' in response_data
    assert 'icon' in response_data
    assert 'type' in response_data
    assert 'doctor' in response_data


def test_visual_skin_detector_normal_skin(client):
    """Test that the Visual Skin Detector API returns 'Normal Skin' when Gemini flags it as normal."""
    import io
    from unittest.mock import patch, MagicMock
    with patch('PIL.Image.open') as mock_open, \
         patch('app.client.models.generate_content') as mock_gen:
        
        mock_img = MagicMock()
        mock_open.return_value.convert.return_value = mock_img
        
        mock_response = MagicMock()
        mock_response.text = '{"is_skin_image": true, "is_closeup_skin_lesion": true, "is_normal_skin": true, "confidence": 98.0, "reason": "Clear healthy skin"}'
        mock_gen.return_value = mock_response
        
        data = dict(
            image=(io.BytesIO(b"fake image bytes"), 'test.jpg')
        )
        rv = client.post('/api/predict_visual', data=data, content_type='multipart/form-data')
        assert rv.status_code == 200
        assert rv.is_json
        res_data = rv.get_json()
        assert res_data['disease'] == "Normal Skin (No Anomaly Detected)"
        assert res_data['risk'] == "Low"
        assert "98.0%" in res_data['confidence']
        assert res_data['icon'] == "fa-check-circle"
        assert res_data['type'] == "bg-success"


def test_visual_skin_detector_not_skin(client):
    """Test that the Visual Skin Detector API detects non-skin images."""
    import io
    from unittest.mock import patch, MagicMock
    with patch('PIL.Image.open') as mock_open, \
         patch('app.client.models.generate_content') as mock_gen:
        
        mock_img = MagicMock()
        mock_open.return_value.convert.return_value = mock_img
        
        mock_response = MagicMock()
        mock_response.text = '{"is_skin_image": false, "is_closeup_skin_lesion": false, "is_normal_skin": false, "confidence": 99.5, "reason": "Not skin"}'
        mock_gen.return_value = mock_response
        
        data = dict(
            image=(io.BytesIO(b"fake image bytes"), 'test.jpg')
        )
        rv = client.post('/api/predict_visual', data=data, content_type='multipart/form-data')
        assert rv.status_code == 200
        assert rv.is_json
        res_data = rv.get_json()
        assert res_data['disease'] == "Not a Skin Image"
        assert res_data['risk'] == "Low"
        assert "99.5%" in res_data['confidence']
        assert res_data['icon'] == "fa-triangle-exclamation"


def test_visual_skin_detector_selfie(client):
    """Test that the Visual Skin Detector API detects face selfies/portraits."""
    import io
    from unittest.mock import patch, MagicMock
    with patch('PIL.Image.open') as mock_open, \
         patch('app.client.models.generate_content') as mock_gen:
        
        mock_img = MagicMock()
        mock_open.return_value.convert.return_value = mock_img
        
        mock_response = MagicMock()
        mock_response.text = '{"is_skin_image": true, "is_closeup_skin_lesion": false, "is_normal_skin": false, "confidence": 95.0, "reason": "Face selfie"}'
        mock_gen.return_value = mock_response
        
        data = dict(
            image=(io.BytesIO(b"fake image bytes"), 'test.jpg')
        )
        rv = client.post('/api/predict_visual', data=data, content_type='multipart/form-data')
        assert rv.status_code == 200
        assert rv.is_json
        res_data = rv.get_json()
        assert res_data['disease'] == "Face / Selfie Image Detected"
        assert res_data['risk'] == "Low"
        assert "95.0%" in res_data['confidence']
        assert res_data['icon'] == "fa-user"
        assert res_data['type'] == "bg-warning"


def test_visual_skin_detector_anomaly(client):
    """Test that the Visual Skin Detector API successfully extracts and returns Gemini's diagnosis for anomalies."""
    import io
    from unittest.mock import patch, MagicMock
    with patch('PIL.Image.open') as mock_open, \
         patch('app.client.models.generate_content') as mock_gen:
        
        mock_img = MagicMock()
        mock_open.return_value.convert.return_value = mock_img
        
        mock_response = MagicMock()
        mock_response.text = '{"is_skin_image": true, "is_closeup_skin_lesion": true, "is_normal_skin": false, "disease": "Eczema Flare-up", "risk": "Moderate", "precaution": "Moisturize regularly", "doctor": "Dermatologist", "confidence": 92.4, "reason": "Dry red patches"}'
        mock_gen.return_value = mock_response
        
        data = dict(
            image=(io.BytesIO(b"fake image bytes"), 'test.jpg')
        )
        rv = client.post('/api/predict_visual', data=data, content_type='multipart/form-data')
        assert rv.status_code == 200
        assert rv.is_json
        res_data = rv.get_json()
        assert res_data['disease'] == "Eczema Flare-up"
        assert res_data['risk'] == "Moderate"
        assert "92.4%" in res_data['confidence']
        assert res_data['icon'] == "fa-allergies"
        assert res_data['type'] == "bg-warning"
        assert res_data['doctor'] == "Dermatologist"
        assert res_data['offline_mode'] is False


def test_healthcare_plan_loads_for_patient(client):
    """Test that a logged-in patient can load the care plan page successfully."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.get('/care_plan')
    assert rv.status_code == 200
    assert b'AI Patient Care Plan' in rv.data


def test_diet_tracker_loads_for_patient(client):
    """Test that a logged-in patient can load the diet tracker page successfully."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.get('/diet_tracker')
    assert rv.status_code == 200
    assert b'Diet' in rv.data or b'Calorie' in rv.data



def test_prescription_scanner_loads_for_patient(client):
    """Test that a logged-in patient can load the prescription scanner page successfully."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.get('/prescription_scanner')
    assert rv.status_code == 200
    assert b'Scan' in rv.data or b'Prescription' in rv.data


def test_exercise_tracker_loads_for_patient(client):
    """Test that a logged-in patient can load the exercise tracker page successfully."""
    from app import User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        patient = User.query.filter_by(email="patient@test.com").first()
        if not patient:
            patient = User(fullname="Test Patient", email="patient@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
            db.session.add(patient)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user'] = 'patient@test.com'
        sess['fullname'] = 'Test Patient'
        sess['role'] = 'patient'

    rv = client.get('/exercise_tracker')
    assert rv.status_code == 200
    assert b'AI Exercise Assistant' in rv.data


def test_complete_appointment(client):
    """Test that a doctor can mark an appointment as completed successfully."""
    from app import User, Appointment
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        # Setup doctor and patient
        patient = User(fullname="Test Patient Comp", email="pat_comp@test.com", password_hash=generate_password_hash("Pass123!"), role="patient")
        doctor = User(fullname="Test Doctor Comp", email="doc_comp@test.com", password_hash=generate_password_hash("Pass123!"), role="doctor", city="Ballari (Bellary)")
        db.session.add_all([patient, doctor])
        db.session.commit()
        
        # Create an appointment
        appt = Appointment(doctor_id=doctor.id, patient_id=patient.id, date="2026-06-12", time_slot="09:00 AM - 09:30 AM", status="Scheduled")
        db.session.add(appt)
        db.session.commit()
        appt_id = appt.id
        
    # Authenticate as doctor
    with client.session_transaction() as sess:
        sess['user'] = 'doc_comp@test.com'
        sess['fullname'] = 'Test Doctor Comp'
        sess['role'] = 'doctor'
        
    # Mark as completed
    rv = client.post('/api/complete_appointment', json={'appointment_id': appt_id})
    assert rv.status_code == 200
    assert rv.get_json()['success'] is True
    
    # Verify DB state
    with app.app_context():
        db_appt = db.session.get(Appointment, appt_id)
        assert db_appt.status == 'Completed'


