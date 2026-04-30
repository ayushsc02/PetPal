# 🐾 PetPal — Pet Disease Diagnosis Expert System


Project URL : http://13.206.96.229:5000/



An AI-powered expert system for pet disease diagnosis built with Python, Flask, scikit-learn, and vanilla HTML/CSS/JS.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the ML Model (First-time only)
```bash
cd models
python train_model.py
cd ..
```

### 3. Run the App
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 📁 Project Structure

```
petpal/
├── app.py                  # Flask backend & API routes
├── requirements.txt        # Python dependencies
├── models/
│   ├── train_model.py      # ML model training script
│   ├── models.pkl          # Trained Random Forest models (generated)
│   ├── label_encoders.pkl  # Label encoders (generated)
│   ├── symptoms.json       # All symptoms list (generated)
│   └── disease_data.json   # Disease knowledge base (generated)
├── static/
│   ├── css/style.css       # Complete UI stylesheet
│   └── js/main.js          # Frontend JavaScript
└── templates/
    └── index.html          # Main HTML template
```

---

## 🤖 How It Works

### ML Architecture
- **Algorithm**: Random Forest Classifier (150 decision trees)
- **Training**: One model per pet type, trained on symptom-disease pairs
- **Input**: Binary feature vector of 94 symptoms
- **Output**: Top-3 ranked disease predictions with confidence scores

### Knowledge Base
- **6 Pet Types**: Dog, Cat, Bird, Rabbit, Fish, Hamster
- **34+ Diseases**: With descriptions, severity, and care suggestions
- **94 Symptoms**: Species-specific symptom lists

### API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main UI |
| `/api/pets` | GET | List supported pets |
| `/api/symptoms/<pet_type>` | GET | Get symptoms for pet type |
| `/api/diagnose` | POST | Run diagnosis |
| `/api/chat` | POST | Chat with assistant |

---

## 🎯 Features

- ✅ AI-powered disease diagnosis (Random Forest ML)
- ✅ 6 pet types supported
- ✅ 34+ disease knowledge base
- ✅ Confidence-ranked results
- ✅ Severity classification (Critical / Moderate / Mild)
- ✅ Actionable care suggestions
- ✅ Floating chatbot assistant
- ✅ Symptom search/filter
- ✅ Responsive design
- ✅ REST API (deployable)

---

## ⚠️ Disclaimer

PetPal is an educational expert system built for an AI laboratory project. It is **not** a substitute for professional veterinary advice. Always consult a licensed veterinarian for proper diagnosis and treatment.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| ML | scikit-learn (Random Forest) |
| Backend | Python + Flask |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Fonts | Google Fonts (Nunito + Fraunces) |
| Deployment | Any Python host (Render, Railway, PythonAnywhere) |
