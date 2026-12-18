import os
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_medical_report_pdf(filename, patient_info, test_results, summary_info):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    primary_color = colors.HexColor("#0f172a") # Dark Slate
    teal_color = colors.HexColor("#0d9488")    # Teal accent
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=teal_color,
        alignment=0
    )

    section_header = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=primary_color,
        spaceBefore=10,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#334155")
    )

    bold_body = ParagraphStyle(
        'BoldBodyCustom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=14,
        textColor=primary_color
    )

    story = []

    # 1. Header Banner
    header_data = [
        [
            Paragraph("<b>MEDASSIST DIAGNOSTIC LABORATORIES</b><br/><font size=8 color='#64748b'>Advanced AI-Enabled Clinical Diagnostics & Risk Assessment Center</font>", title_style),
            Paragraph("<b>REPORT ID:</b> " + patient_info['report_id'] + "<br/><b>DATE:</b> " + patient_info['date'], ParagraphStyle('HeaderRight', parent=body_style, alignment=2))
        ]
    ]
    header_table = Table(header_data, colWidths=[360, 180])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=1.5, color=teal_color, spaceBefore=4, spaceAfter=12))

    # 2. Patient Demographics Block
    demo_data = [
        [
            Paragraph("<b>Patient Name:</b> " + patient_info['name'], body_style),
            Paragraph("<b>Age / Gender:</b> " + str(patient_info['age']) + " Y / " + patient_info['gender'], body_style)
        ],
        [
            Paragraph("<b>Patient ID:</b> " + patient_info['patient_id'], body_style),
            Paragraph("<b>Referred By:</b> " + patient_info['doctor'], body_style)
        ],
        [
            Paragraph("<b>Panel Evaluated:</b> " + patient_info['panel'], body_style),
            Paragraph("<b>Risk Status:</b> <font color='" + summary_info['risk_color'] + "'><b>" + summary_info['risk_level'] + "</b></font>", body_style)
        ]
    ]
    demo_table = Table(demo_data, colWidths=[270, 270])
    demo_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(demo_table)
    story.append(Spacer(1, 14))

    # 3. Lab Test Results Table
    story.append(Paragraph("Laboratory Test Findings", section_header))
    
    table_headers = [
        Paragraph("<b>Test Parameter</b>", bold_body),
        Paragraph("<b>Observed Result</b>", bold_body),
        Paragraph("<b>Reference Interval</b>", bold_body),
        Paragraph("<b>Unit</b>", bold_body),
        Paragraph("<b>Risk Flag</b>", bold_body)
    ]
    
    table_rows = [table_headers]
    for item in test_results:
        flag_color = item.get('flag_color', '#334155')
        flag_html = f"<font color='{flag_color}'><b>{item['flag']}</b></font>"
        table_rows.append([
            Paragraph(item['name'], body_style),
            Paragraph(f"<b>{item['result']}</b>", body_style),
            Paragraph(item['reference'], body_style),
            Paragraph(item['unit'], body_style),
            Paragraph(flag_html, body_style)
        ])

    results_table = Table(table_rows, colWidths=[160, 95, 125, 60, 100])
    results_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('TEXTCOLOR', (0,0), (-1,0), primary_color),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(results_table)
    story.append(Spacer(1, 14))

    # 4. Clinical Rationale & Risk Assessment Block
    story.append(Paragraph("AI Diagnostic Summary & Clinical Assessment", section_header))

    risk_badge_bg = summary_info['risk_bg']
    assessment_content = [
        [
            Paragraph(f"<b>Diagnostic Classification:</b> {summary_info['diagnosis']}", bold_body),
            Paragraph(f"<b>Overall Risk Badge:</b> <font color='{summary_info['risk_color']}'><b>{summary_info['risk_level']}</b></font>", bold_body)
        ],
        [
            Paragraph(f"<b>Clinical Rationale:</b><br/>{summary_info['rationale']}", body_style),
            Paragraph(f"<b>Recommended Action:</b><br/>{summary_info['recommendation']}", body_style)
        ]
    ]
    assessment_table = Table(assessment_content, colWidths=[270, 270])
    assessment_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor(risk_badge_bg)),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(assessment_table)
    story.append(Spacer(1, 18))

    # 5. Doctor Signature Footer
    footer_data = [
        [
            Paragraph("<b>Verified By:</b> Dr. Satish Patil, MD (Pathology)<br/><font size=8 color='#64748b'>Chief Pathologist, MedAssist Labs</font>", body_style),
            Paragraph("<b>Digital Signature:</b> VALIDATED<br/><font size=8 color='#0d9488'>SHA-256 Hash Verified</font>", ParagraphStyle('FootRight', parent=body_style, alignment=2))
        ]
    ]
    footer_table = Table(footer_data, colWidths=[300, 240])
    footer_table.setStyle(TableStyle([
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('LINEABOVE', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
    ]))
    story.append(KeepTogether(footer_table))

    doc.build(story)
    print(f"Report generated successfully: {filename}")

def generate_all_reports():
    os.makedirs("sample_reports", exist_ok=True)
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")

    reports_data = [
        # ==================== 1. DIABETES (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_1a_diabetes_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-DIA-001', 'date': today_str, 'doctor': 'Dr. Satish Patil', 'panel': 'Diabetes & Glycemic Panel'},
            'results': [
                {'name': 'Fasting Blood Glucose', 'result': '88', 'reference': '70 - 99', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Post-Prandial Glucose', 'result': '115', 'reference': '< 140', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'HbA1c (Glycated Hemoglobin)', 'result': '5.2', 'reference': '< 5.7', 'unit': '%', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Fasting Serum Insulin', 'result': '6.4', 'reference': '2.6 - 24.9', 'unit': 'uIU/mL', 'flag': 'Normal', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Normal Glycemic Status (No Diabetic Risk)',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Fasting glucose (88 mg/dL) and HbA1c (5.2%) are in optimal reference ranges.',
                'recommendation': 'Maintain healthy diet and regular physical activity. Recheck annually.'
            }
        },
        {
            'file': 'sample_reports/report_1b_diabetes_moderate_risk.pdf',
            'info': {'name': 'Priya Patel', 'age': 45, 'gender': 'Female', 'patient_id': 'PAT-1002', 'report_id': 'REP-DIA-002', 'date': today_str, 'doctor': 'Dr. Satish Patil', 'panel': 'Diabetes & Glycemic Panel'},
            'results': [
                {'name': 'Fasting Blood Glucose', 'result': '112', 'reference': '70 - 99', 'unit': 'mg/dL', 'flag': 'Elevated (Prediabetes)', 'flag_color': '#d97706'},
                {'name': 'Post-Prandial Glucose', 'result': '165', 'reference': '< 140', 'unit': 'mg/dL', 'flag': 'Impaired Glucose Tolerance', 'flag_color': '#d97706'},
                {'name': 'HbA1c (Glycated Hemoglobin)', 'result': '6.1', 'reference': '< 5.7', 'unit': '%', 'flag': 'Prediabetes Range', 'flag_color': '#d97706'},
                {'name': 'Fasting Serum Insulin', 'result': '18.2', 'reference': '2.6 - 24.9', 'unit': 'uIU/mL', 'flag': 'Borderline High', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Prediabetes & Impaired Fasting Glucose',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Fasting glucose of 112 mg/dL and HbA1c of 6.1% indicate insulin resistance and prediabetes.',
                'recommendation': 'Adopt a low-glycemic dietary plan, 150 min/week aerobic exercise, and re-evaluate HbA1c in 3 months.'
            }
        },
        {
            'file': 'sample_reports/report_1c_diabetes_high_risk.pdf',
            'info': {'name': 'Sunita Rao', 'age': 55, 'gender': 'Female', 'patient_id': 'PAT-1004', 'report_id': 'REP-DIA-003', 'date': today_str, 'doctor': 'Dr. Satish Patil', 'panel': 'Diabetes & Glycemic Panel'},
            'results': [
                {'name': 'Fasting Blood Glucose', 'result': '215', 'reference': '70 - 99', 'unit': 'mg/dL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'Post-Prandial Glucose', 'result': '290', 'reference': '< 140', 'unit': 'mg/dL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'HbA1c (Glycated Hemoglobin)', 'result': '9.8', 'reference': '< 5.7', 'unit': '%', 'flag': 'Uncontrolled Diabetes', 'flag_color': '#dc2626'},
                {'name': 'Urine Glucose', 'result': '+++ (Positive)', 'reference': 'Negative', 'unit': 'Qualitative', 'flag': 'Glucosuria', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Uncontrolled Type 2 Diabetes Mellitus',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Fasting glucose of 215 mg/dL and HbA1c of 9.8% reveal severe chronic hyperglycemia.',
                'recommendation': 'Immediate endocrinology consult, initiation of insulin/Metformin therapy, and strict daily glucose tracking.'
            }
        },

        # ==================== 2. CARDIOVASCULAR / HEART (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_2a_cardiac_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-CAR-001', 'date': today_str, 'doctor': 'Dr. Ramesh Rao', 'panel': 'Cardiovascular & Lipid Panel'},
            'results': [
                {'name': 'Total Serum Cholesterol', 'result': '165', 'reference': '< 200', 'unit': 'mg/dL', 'flag': 'Optimal', 'flag_color': '#16a34a'},
                {'name': 'LDL Cholesterol (Bad)', 'result': '88', 'reference': '< 100', 'unit': 'mg/dL', 'flag': 'Optimal', 'flag_color': '#16a34a'},
                {'name': 'HDL Cholesterol (Good)', 'result': '56', 'reference': '> 40', 'unit': 'mg/dL', 'flag': 'Healthy High', 'flag_color': '#16a34a'},
                {'name': 'Triglycerides', 'result': '110', 'reference': '< 150', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Optimal Cardiovascular & Vascular Health',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Total cholesterol (165 mg/dL) and LDL (88 mg/dL) demonstrate excellent lipid profile.',
                'recommendation': 'Continue heart-healthy diet, regular physical exercise, and annual screening.'
            }
        },
        {
            'file': 'sample_reports/report_2b_cardiac_moderate_risk.pdf',
            'info': {'name': 'Priya Patel', 'age': 48, 'gender': 'Female', 'patient_id': 'PAT-1002', 'report_id': 'REP-CAR-002', 'date': today_str, 'doctor': 'Dr. Ramesh Rao', 'panel': 'Cardiovascular & Lipid Panel'},
            'results': [
                {'name': 'Total Serum Cholesterol', 'result': '235', 'reference': '< 200', 'unit': 'mg/dL', 'flag': 'Elevated', 'flag_color': '#d97706'},
                {'name': 'LDL Cholesterol (Bad)', 'result': '148', 'reference': '< 100', 'unit': 'mg/dL', 'flag': 'Borderline High', 'flag_color': '#d97706'},
                {'name': 'HDL Cholesterol (Good)', 'result': '44', 'reference': '> 50', 'unit': 'mg/dL', 'flag': 'Slightly Low', 'flag_color': '#d97706'},
                {'name': 'Resting Blood Pressure', 'result': '138/88', 'reference': '< 120/80', 'unit': 'mmHg', 'flag': 'Stage 1 HTN', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Moderate Atherogenic & Hypertensive Risk',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Elevated cholesterol (235 mg/dL) and BP (138/88 mmHg) suggest moderate 10-year ASCVD risk.',
                'recommendation': 'Adopt DASH diet, lower sodium intake, increase aerobic exercise, and recheck in 6 weeks.'
            }
        },
        {
            'file': 'sample_reports/report_2c_cardiac_high_risk.pdf',
            'info': {'name': 'Vikram Rathore', 'age': 57, 'gender': 'Male', 'patient_id': 'PAT-1014', 'report_id': 'REP-CAR-003', 'date': today_str, 'doctor': 'Dr. Ramesh Rao', 'panel': 'Cardiovascular & Lipid Panel'},
            'results': [
                {'name': 'Total Serum Cholesterol', 'result': '295', 'reference': '< 200', 'unit': 'mg/dL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'LDL Cholesterol (Bad)', 'result': '195', 'reference': '< 100', 'unit': 'mg/dL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'High-Sensitivity CRP', 'result': '6.4', 'reference': '< 1.0', 'unit': 'mg/L', 'flag': 'HIGH VASCULAR INFLAMMATION', 'flag_color': '#dc2626'},
                {'name': 'Resting Blood Pressure', 'result': '165/102', 'reference': '< 120/80', 'unit': 'mmHg', 'flag': 'Stage 2 HTN', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Severe Atherosclerotic & Ischemic Heart Disease Risk',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Markedly high LDL (195 mg/dL), hs-CRP (6.4 mg/L), and severe HTN indicate high risk for myocardial infarction.',
                'recommendation': 'Immediate cardiologist consultation, high-intensity Statin therapy, and coronary calcium scoring.'
            }
        },

        # ==================== 3. CHRONIC KIDNEY DISEASE / RENAL (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_3a_kidney_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-KID-001', 'date': today_str, 'doctor': 'Dr. Priya Deshmukh', 'panel': 'Renal Function Panel'},
            'results': [
                {'name': 'Serum Creatinine', 'result': '0.9', 'reference': '0.7 - 1.3', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Blood Urea Nitrogen (BUN)', 'result': '12', 'reference': '7 - 20', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'eGFR (Calculated)', 'result': '105', 'reference': '> 90', 'unit': 'mL/min/1.73m²', 'flag': 'Optimal Renal Function', 'flag_color': '#16a34a'},
                {'name': 'Urine Albumin / Creatinine', 'result': '12', 'reference': '< 30', 'unit': 'mg/g', 'flag': 'Normal', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Healthy Renal Function (No Kidney Disease)',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Creatinine (0.9 mg/dL) and eGFR (105 mL/min) demonstrate healthy renal filtration.',
                'recommendation': 'Maintain adequate hydration and routine annual wellness checks.'
            }
        },
        {
            'file': 'sample_reports/report_3b_kidney_moderate_risk.pdf',
            'info': {'name': 'Kavita Reddy', 'age': 40, 'gender': 'Female', 'patient_id': 'PAT-1008', 'report_id': 'REP-KID-002', 'date': today_str, 'doctor': 'Dr. Priya Deshmukh', 'panel': 'Renal Function Panel'},
            'results': [
                {'name': 'Serum Creatinine', 'result': '1.5', 'reference': '0.6 - 1.1', 'unit': 'mg/dL', 'flag': 'Elevated', 'flag_color': '#d97706'},
                {'name': 'Blood Urea Nitrogen (BUN)', 'result': '26', 'reference': '7 - 20', 'unit': 'mg/dL', 'flag': 'Mild Elevation', 'flag_color': '#d97706'},
                {'name': 'eGFR (Calculated)', 'result': '52', 'reference': '> 90', 'unit': 'mL/min/1.73m²', 'flag': 'Stage 3a Mild-Mod CKD', 'flag_color': '#d97706'},
                {'name': 'Urine Albumin / Creatinine', 'result': '85', 'reference': '< 30', 'unit': 'mg/g', 'flag': 'Microalbuminuria', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Stage 3a Mild-to-Moderate Chronic Kidney Disease',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Creatinine of 1.5 mg/dL and eGFR of 52 mL/min reveal early stage kidney filtration reduction.',
                'recommendation': 'Nephrology evaluation, strict BP control (<130/80), avoid NSAIDs, and recheck in 8 weeks.'
            }
        },
        {
            'file': 'sample_reports/report_3c_kidney_high_risk.pdf',
            'info': {'name': 'Rajesh Verma', 'age': 61, 'gender': 'Male', 'patient_id': 'PAT-1003', 'report_id': 'REP-KID-003', 'date': today_str, 'doctor': 'Dr. Priya Deshmukh', 'panel': 'Renal Function Panel'},
            'results': [
                {'name': 'Serum Creatinine', 'result': '2.8', 'reference': '0.7 - 1.3', 'unit': 'mg/dL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'Blood Urea Nitrogen (BUN)', 'result': '48', 'reference': '7 - 20', 'unit': 'mg/dL', 'flag': 'HIGH', 'flag_color': '#dc2626'},
                {'name': 'eGFR (Calculated)', 'result': '24', 'reference': '> 90', 'unit': 'mL/min/1.73m²', 'flag': 'Stage 4 Severe CKD', 'flag_color': '#dc2626'},
                {'name': 'Serum Potassium', 'result': '5.4', 'reference': '3.5 - 5.0', 'unit': 'mEq/L', 'flag': 'Hyperkalemia', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Stage 4 Severe Chronic Kidney Disease',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Markedly high creatinine (2.8 mg/dL) and low eGFR (24 mL/min) indicate severe renal insufficiency.',
                'recommendation': 'Urgent nephrology consult required. Renal protection protocol, pre-dialysis planning, and strict low-K+ diet.'
            }
        },

        # ==================== 4. PARKINSON'S DISEASE (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_4a_parkinsons_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-PAR-001', 'date': today_str, 'doctor': 'Dr. Girish Joshi', 'panel': 'Vocal & Neuro-Motor Biomarker Panel'},
            'results': [
                {'name': 'Jitter (Pitch Perturbation)', 'result': '0.42', 'reference': '< 1.00', 'unit': '%', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Shimmer (Amplitude Perturbation)', 'result': '0.18', 'reference': '< 0.35', 'unit': 'dB', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Harmonics-to-Noise Ratio (HNR)', 'result': '24.5', 'reference': '> 20.0', 'unit': 'dB', 'flag': 'Optimal Clarity', 'flag_color': '#16a34a'},
                {'name': 'Fundamental Frequency SD', 'result': '4.2', 'reference': '< 10.0', 'unit': 'Hz', 'flag': 'Stable Voice', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Normal Acoustic & Vocal Stability (No Parkinsonian Markers)',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Jitter (0.42%) and Shimmer (0.18 dB) indicate excellent vocal fold harmonic stability.',
                'recommendation': 'No neurological follow-up required. Maintain general health.'
            }
        },
        {
            'file': 'sample_reports/report_4b_parkinsons_moderate_risk.pdf',
            'info': {'name': 'Siddharth Joshi', 'age': 52, 'gender': 'Male', 'patient_id': 'PAT-1009', 'report_id': 'REP-PAR-002', 'date': today_str, 'doctor': 'Dr. Girish Joshi', 'panel': 'Vocal & Neuro-Motor Biomarker Panel'},
            'results': [
                {'name': 'Jitter (Pitch Perturbation)', 'result': '1.08', 'reference': '< 1.00', 'unit': '%', 'flag': 'Borderline High', 'flag_color': '#d97706'},
                {'name': 'Shimmer (Amplitude Perturbation)', 'result': '0.38', 'reference': '< 0.35', 'unit': 'dB', 'flag': 'Slight Tremor', 'flag_color': '#d97706'},
                {'name': 'Harmonics-to-Noise Ratio (HNR)', 'result': '18.2', 'reference': '> 20.0', 'unit': 'dB', 'flag': 'Slight Noise', 'flag_color': '#d97706'},
                {'name': 'Fundamental Frequency SD', 'result': '11.5', 'reference': '< 10.0', 'unit': 'Hz', 'flag': 'Mild Variance', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Mild Neuro-Vocal Tremor & Dysphonia Markers',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Borderline jitter (1.08%) and shimmer (0.38 dB) suggest early subtle acoustic vocal instability.',
                'recommendation': 'Neurological follow-up in 3 months. Acoustic vocal therapy and motor dexterity monitoring.'
            }
        },
        {
            'file': 'sample_reports/report_4c_parkinsons_high_risk.pdf',
            'info': {'name': 'Ramesh Kulkarni', 'age': 64, 'gender': 'Male', 'patient_id': 'PAT-1005', 'report_id': 'REP-PAR-003', 'date': today_str, 'doctor': 'Dr. Girish Joshi', 'panel': 'Vocal & Neuro-Motor Biomarker Panel'},
            'results': [
                {'name': 'Jitter (Pitch Perturbation)', 'result': '1.48', 'reference': '< 1.00', 'unit': '%', 'flag': 'ELEVATED', 'flag_color': '#dc2626'},
                {'name': 'Shimmer (Amplitude Perturbation)', 'result': '0.52', 'reference': '< 0.35', 'unit': 'dB', 'flag': 'ELEVATED', 'flag_color': '#dc2626'},
                {'name': 'Harmonics-to-Noise Ratio (HNR)', 'result': '14.2', 'reference': '> 20.0', 'unit': 'dB', 'flag': 'REDUCED', 'flag_color': '#dc2626'},
                {'name': 'Fundamental Frequency SD', 'result': '18.4', 'reference': '< 10.0', 'unit': 'Hz', 'flag': 'Vocal Tremor', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Parkinsonian Dysphonia & Neurological Tremor Biomarkers',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Elevated jitter (1.48%) and shimmer (0.52 dB) with reduced HNR reveal basal ganglia neuro-motor tremor.',
                'recommendation': 'Neurology referral for UPDRS motor exam, DaTscan imaging, and levodopa therapy initiation.'
            }
        },

        # ==================== 5. DERMATOLOGY / SKIN LESION (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_5a_skin_low_risk.pdf',
            'info': {'name': 'Vikramaditya Hegde', 'age': 42, 'gender': 'Male', 'patient_id': 'PAT-1007', 'report_id': 'REP-SKI-001', 'date': today_str, 'doctor': 'Dr. Esha Hegde', 'panel': 'Dermatological AI Lesion Scan'},
            'results': [
                {'name': 'Lesion Asymmetry Index', 'result': '0.4', 'reference': '< 1.5', 'unit': 'Index', 'flag': 'Symmetric', 'flag_color': '#16a34a'},
                {'name': 'Border Irregularity Score', 'result': '0.6', 'reference': '< 2.0', 'unit': 'Score', 'flag': 'Well-Defined', 'flag_color': '#16a34a'},
                {'name': 'Color Palette Uniformity', 'result': 'Uniform Light Brown', 'reference': 'Uniform Tan', 'unit': 'Qualitative', 'flag': 'Monochromatic', 'flag_color': '#16a34a'},
                {'name': 'Lesion Maximum Diameter', 'result': '3.1', 'reference': '< 6.0', 'unit': 'mm', 'flag': 'Normal Size', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Benign Melanocytic Nevus (No Malignancy)',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Dermoscopic scan shows symmetrical geometry, smooth well-circumscribed borders, and uniform brown pigment.',
                'recommendation': 'Routine annual skin self-examinations. Apply SPF 30+ sunscreen.'
            }
        },
        {
            'file': 'sample_reports/report_5b_skin_moderate_risk.pdf',
            'info': {'name': 'Meera Iyer', 'age': 38, 'gender': 'Female', 'patient_id': 'PAT-1015', 'report_id': 'REP-SKI-002', 'date': today_str, 'doctor': 'Dr. Esha Hegde', 'panel': 'Dermatological AI Lesion Scan'},
            'results': [
                {'name': 'Lesion Asymmetry Index', 'result': '1.8', 'reference': '< 1.5', 'unit': 'Index', 'flag': 'Mildly Asymmetric', 'flag_color': '#d97706'},
                {'name': 'Border Irregularity Score', 'result': '2.4', 'reference': '< 2.0', 'unit': 'Score', 'flag': 'Notched Border', 'flag_color': '#d97706'},
                {'name': 'Color Palette Uniformity', 'result': 'Tan & Dark Brown', 'reference': 'Uniform Tan', 'unit': 'Qualitative', 'flag': 'Dual Tone', 'flag_color': '#d97706'},
                {'name': 'Lesion Maximum Diameter', 'result': '5.8', 'reference': '< 6.0', 'unit': 'mm', 'flag': 'Borderline Size', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Atypical Dysplastic Nevus (Moderate Suspicion)',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Mild asymmetry (1.8) and notched borders (2.4) indicate an atypical dysplastic mole.',
                'recommendation': 'Dermatology consultation for dermoscopy mapping. Re-evaluate in 30 days for any growth changes.'
            }
        },
        {
            'file': 'sample_reports/report_5c_skin_high_risk.pdf',
            'info': {'name': 'Ananya Deshmukh', 'age': 29, 'gender': 'Female', 'patient_id': 'PAT-1006', 'report_id': 'REP-SKI-003', 'date': today_str, 'doctor': 'Dr. Esha Hegde', 'panel': 'Dermatological AI Lesion Scan'},
            'results': [
                {'name': 'Lesion Asymmetry Index', 'result': '3.8', 'reference': '< 1.5', 'unit': 'Index', 'flag': 'Asymmetric', 'flag_color': '#dc2626'},
                {'name': 'Border Irregularity Score', 'result': '4.2', 'reference': '< 2.0', 'unit': 'Score', 'flag': 'Irregular Jagged', 'flag_color': '#dc2626'},
                {'name': 'Color Palette Uniformity', 'result': 'Dark Brown/Black/Blue', 'reference': 'Uniform Tan', 'unit': 'Qualitative', 'flag': 'Polychromatic', 'flag_color': '#dc2626'},
                {'name': 'Lesion Maximum Diameter', 'result': '7.8', 'reference': '< 6.0', 'unit': 'mm', 'flag': 'CRITICAL SIZE', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Malignant Melanoma Suspected (ABCDE Positive)',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'High asymmetry (3.8), jagged borders (4.2), and multi-pigmentation over 7.8mm diameter reveal melanoma risk.',
                'recommendation': 'Immediate full-thickness excisional biopsy required by a dermatologist within 72 hours.'
            }
        },

        # ==================== 6. THYROID HEALTH (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_6a_thyroid_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-THY-001', 'date': today_str, 'doctor': 'Dr. Kiran Kumar', 'panel': 'Thyroid Hormone Function Panel'},
            'results': [
                {'name': 'Thyroid Stimulating Hormone (TSH)', 'result': '2.10', 'reference': '0.45 - 4.50', 'unit': 'uIU/mL', 'flag': 'Optimal', 'flag_color': '#16a34a'},
                {'name': 'Free T4 (Thyroxine)', 'result': '1.25', 'reference': '0.82 - 1.77', 'unit': 'ng/dL', 'flag': 'Optimal', 'flag_color': '#16a34a'},
                {'name': 'Free T3 (Triiodothyronine)', 'result': '3.10', 'reference': '2.00 - 4.40', 'unit': 'pg/mL', 'flag': 'Optimal', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Normal Euthyroid Status',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'TSH (2.10 uIU/mL) and Free T4 (1.25 ng/dL) are in ideal physiological reference ranges.',
                'recommendation': 'Routine annual endocrine screening.'
            }
        },
        {
            'file': 'sample_reports/report_6b_thyroid_moderate_risk.pdf',
            'info': {'name': 'Siddharth Joshi', 'age': 39, 'gender': 'Male', 'patient_id': 'PAT-1009', 'report_id': 'REP-THY-002', 'date': today_str, 'doctor': 'Dr. Kiran Kumar', 'panel': 'Thyroid Hormone Function Panel'},
            'results': [
                {'name': 'Thyroid Stimulating Hormone (TSH)', 'result': '7.20', 'reference': '0.45 - 4.50', 'unit': 'uIU/mL', 'flag': 'Elevated TSH', 'flag_color': '#d97706'},
                {'name': 'Free T4 (Thyroxine)', 'result': '0.88', 'reference': '0.82 - 1.77', 'unit': 'ng/dL', 'flag': 'Low Normal', 'flag_color': '#d97706'},
                {'name': 'Anti-TPO Antibodies', 'result': '125', 'reference': '< 35', 'unit': 'IU/mL', 'flag': 'Positive', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Subclinical Autoimmune Hypothyroidism',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Elevated TSH of 7.2 uIU/mL with positive anti-TPO titers indicates subclinical thyroid gland failure.',
                'recommendation': 'Monitor TSH in 6 weeks. Consider low-dose Levothyroxine replacement if symptomatic.'
            }
        },
        {
            'file': 'sample_reports/report_6c_thyroid_high_risk.pdf',
            'info': {'name': 'Aditi Joshi', 'age': 44, 'gender': 'Female', 'patient_id': 'PAT-1016', 'report_id': 'REP-THY-003', 'date': today_str, 'doctor': 'Dr. Kiran Kumar', 'panel': 'Thyroid Hormone Function Panel'},
            'results': [
                {'name': 'Thyroid Stimulating Hormone (TSH)', 'result': '28.5', 'reference': '0.45 - 4.50', 'unit': 'uIU/mL', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'Free T4 (Thyroxine)', 'result': '0.32', 'reference': '0.82 - 1.77', 'unit': 'ng/dL', 'flag': 'CRITICAL LOW', 'flag_color': '#dc2626'},
                {'name': 'Anti-TPO Antibodies', 'result': '480', 'reference': '< 35', 'unit': 'IU/mL', 'flag': 'HIGH POSITIVE', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Overt Severe Autoimmune Hypothyroidism (Hashimoto Failure)',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Severely elevated TSH (28.5 uIU/mL) and depressed free T4 (0.32 ng/dL) confirm primary thyroid failure.',
                'recommendation': 'Immediate initiation of Levothyroxine (75-100 mcg daily). Endocrinology consult within 7 days.'
            }
        },

        # ==================== 7. LIVER FUNCTION / HEPATIC (LOW, MODERATE, HIGH) ====================
        {
            'file': 'sample_reports/report_7a_liver_low_risk.pdf',
            'info': {'name': 'Aarav Sharma', 'age': 32, 'gender': 'Male', 'patient_id': 'PAT-1001', 'report_id': 'REP-LIV-001', 'date': today_str, 'doctor': 'Dr. Deepak Naik', 'panel': 'Hepatic Function Panel'},
            'results': [
                {'name': 'Alanine Aminotransferase (ALT/SGPT)', 'result': '24', 'reference': '7 - 56', 'unit': 'U/L', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Aspartate Aminotransferase (AST/SGOT)', 'result': '22', 'reference': '10 - 40', 'unit': 'U/L', 'flag': 'Normal', 'flag_color': '#16a34a'},
                {'name': 'Total Serum Bilirubin', 'result': '0.6', 'reference': '0.1 - 1.2', 'unit': 'mg/dL', 'flag': 'Normal', 'flag_color': '#16a34a'}
            ],
            'summary': {
                'diagnosis': 'Normal Hepatic Function',
                'risk_level': 'LOW RISK / NORMAL', 'risk_color': '#16a34a', 'risk_bg': '#f0fdf4',
                'rationale': 'Liver transaminases (ALT 24 U/L, AST 22 U/L) and bilirubin (0.6 mg/dL) are in ideal healthy ranges.',
                'recommendation': 'Maintain healthy lifestyle and balanced diet.'
            }
        },
        {
            'file': 'sample_reports/report_7b_liver_moderate_risk.pdf',
            'info': {'name': 'Meenakshi Sundaram', 'age': 52, 'gender': 'Female', 'patient_id': 'PAT-1010', 'report_id': 'REP-LIV-002', 'date': today_str, 'doctor': 'Dr. Deepak Naik', 'panel': 'Hepatic Function Panel'},
            'results': [
                {'name': 'Alanine Aminotransferase (ALT/SGPT)', 'result': '98', 'reference': '7 - 56', 'unit': 'U/L', 'flag': 'Elevated ALT', 'flag_color': '#d97706'},
                {'name': 'Aspartate Aminotransferase (AST/SGOT)', 'result': '84', 'reference': '10 - 40', 'unit': 'U/L', 'flag': 'Elevated AST', 'flag_color': '#d97706'},
                {'name': 'Gamma-Glutamyl Transferase (GGT)', 'result': '112', 'reference': '9 - 48', 'unit': 'U/L', 'flag': 'Elevated GGT', 'flag_color': '#d97706'}
            ],
            'summary': {
                'diagnosis': 'Non-Alcoholic Fatty Liver Disease (Hepatic Steatosis)',
                'risk_level': 'MODERATE RISK', 'risk_color': '#d97706', 'risk_bg': '#fffbeb',
                'rationale': 'Transaminase elevations (ALT 98 U/L, AST 84 U/L) indicate hepatic steatosis and inflammation.',
                'recommendation': 'Abdominal ultrasound for liver fat quantification. Low-glycemic diet and weight reduction.'
            }
        },
        {
            'file': 'sample_reports/report_7c_liver_high_risk.pdf',
            'info': {'name': 'Devendra Prasad', 'age': 59, 'gender': 'Male', 'patient_id': 'PAT-1017', 'report_id': 'REP-LIV-003', 'date': today_str, 'doctor': 'Dr. Deepak Naik', 'panel': 'Hepatic Function Panel'},
            'results': [
                {'name': 'Alanine Aminotransferase (ALT/SGPT)', 'result': '280', 'reference': '7 - 56', 'unit': 'U/L', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'Aspartate Aminotransferase (AST/SGOT)', 'result': '310', 'reference': '10 - 40', 'unit': 'U/L', 'flag': 'CRITICAL HIGH', 'flag_color': '#dc2626'},
                {'name': 'Total Serum Bilirubin', 'result': '4.8', 'reference': '0.1 - 1.2', 'unit': 'mg/dL', 'flag': 'Hepatocellular Jaundice', 'flag_color': '#dc2626'},
                {'name': 'Serum Albumin', 'result': '2.6', 'reference': '3.5 - 5.5', 'unit': 'g/dL', 'flag': 'Hypoalbuminemia', 'flag_color': '#dc2626'}
            ],
            'summary': {
                'diagnosis': 'Acute Hepatocellular Injury & Severe Hepatitis / Fibrosis Risk',
                'risk_level': 'HIGH RISK / CRITICAL', 'risk_color': '#dc2626', 'risk_bg': '#fef2f2',
                'rationale': 'Marked transaminase surges (> 250 U/L) and elevated bilirubin (4.8 mg/dL) demonstrate acute liver cell necrosis.',
                'recommendation': 'Urgent gastroenterology/hepatology admission. Viral hepatitis screen, liver biopsy, and inpatient management.'
            }
        }
    ]

    for item in reports_data:
        create_medical_report_pdf(item['file'], item['info'], item['results'], item['summary'])

    print(f"\nSuccessfully generated ALL {len(reports_data)} sample PDF reports covering Low, Moderate, and High risks across all 7 major diagnostic disease panels!")

if __name__ == '__main__':
    generate_all_reports()
