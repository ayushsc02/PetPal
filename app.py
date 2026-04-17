from flask import Flask, render_template, request, jsonify
import pickle
import json
import numpy as np
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

# Load models and data
with open(os.path.join(MODEL_DIR, "models.pkl"), "rb") as f:
    models = pickle.load(f)

with open(os.path.join(MODEL_DIR, "label_encoders.pkl"), "rb") as f:
    label_encoders = pickle.load(f)

with open(os.path.join(MODEL_DIR, "symptoms.json"), "r") as f:
    ALL_SYMPTOMS = json.load(f)

with open(os.path.join(MODEL_DIR, "disease_data.json"), "r") as f:
    DISEASE_DATA = json.load(f)

# ─── SYMPTOM DISPLAY NAMES ───────────────────────────────────────────────────
SYMPTOM_DISPLAY = {s: s.replace("_", " ").title() for s in ALL_SYMPTOMS}

# ─── PET-SPECIFIC SYMPTOMS ───────────────────────────────────────────────────
def get_pet_symptoms(pet_type):
    if pet_type not in DISEASE_DATA:
        return []
    pet_symptoms = set()
    for disease_info in DISEASE_DATA[pet_type].values():
        pet_symptoms.update(disease_info["symptoms"])
    return sorted(list(pet_symptoms))


# ─── ROUTES ──────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/symptoms/<pet_type>")
def get_symptoms(pet_type):
    symptoms = get_pet_symptoms(pet_type)
    result = [{"id": s, "label": SYMPTOM_DISPLAY.get(s, s)} for s in symptoms]
    return jsonify({"symptoms": result, "pet_type": pet_type})


@app.route("/api/diagnose", methods=["POST"])
def diagnose():
    data = request.get_json()
    pet_type = data.get("pet_type", "").lower()
    selected_symptoms = data.get("symptoms", [])

    if not pet_type or pet_type not in models:
        return jsonify({"error": "Invalid or unsupported pet type"}), 400

    if len(selected_symptoms) < 2:
        return jsonify({"error": "Please select at least 2 symptoms for accurate diagnosis"}), 400

    # Build feature vector
    symptom_vector = [0] * len(ALL_SYMPTOMS)
    for symptom in selected_symptoms:
        if symptom in ALL_SYMPTOMS:
            symptom_vector[ALL_SYMPTOMS.index(symptom)] = 1

    model = models[pet_type]
    le = label_encoders[pet_type]

    # Get probabilities
    proba = model.predict_proba([symptom_vector])[0]
    classes = le.classes_

    # Top 3 predictions
    top_indices = np.argsort(proba)[::-1][:3]
    results = []

    for idx in top_indices:
        disease_name = classes[idx]
        confidence = float(proba[idx]) * 100
        
        if confidence < 5:
            continue

        disease_info = DISEASE_DATA.get(pet_type, {}).get(disease_name, {})
        results.append({
            "disease": disease_name,
            "confidence": round(confidence, 1),
            "severity": disease_info.get("severity", "Unknown"),
            "description": disease_info.get("description", ""),
            "suggestions": disease_info.get("suggestions", []),
            "matched_symptoms": [s for s in selected_symptoms if s in disease_info.get("symptoms", [])]
        })

    if not results:
        return jsonify({"error": "Could not determine a diagnosis. Please select more specific symptoms."}), 400

    return jsonify({
        "pet_type": pet_type,
        "selected_symptoms": selected_symptoms,
        "diagnoses": results
    })


@app.route("/api/pets")
def get_pets():
    pets = [
        {"id": "dog", "name": "Dog", "emoji": "🐕", "icon": "dog"},
        {"id": "cat", "name": "Cat", "emoji": "🐈", "icon": "cat"},
        {"id": "bird", "name": "Bird", "emoji": "🦜", "icon": "bird"},
        {"id": "rabbit", "name": "Rabbit", "emoji": "🐇", "icon": "rabbit"},
        {"id": "fish", "name": "Fish", "emoji": "🐟", "icon": "fish"},
        {"id": "hamster", "name": "Hamster", "emoji": "🐹", "icon": "hamster"},
    ]
    return jsonify({"pets": pets})


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").lower().strip()

    responses = {
        # Greetings
        "hello": "Hello! 👋 I'm PetPal, your pet health assistant! How can I help you today? You can ask me about pet diseases, symptoms, or use our diagnosis tool above.",
        "hi": "Hi there! 🐾 Welcome to PetPal! I'm here to help with your pet health questions. What would you like to know?",
        "hey": "Hey! 🐶 Great to see you here! Ask me anything about pet health and I'll do my best to help.",
        
        # What can you do
        "what can you do": "I can help you with:\n• 🔍 Identifying common pet diseases\n• 💊 Basic first-aid tips for pets\n• 🏥 When to visit a vet\n• 🥗 Pet diet and nutrition basics\n• 🌡️ Understanding symptoms\n\nUse the Diagnosis Tool above for a full AI-powered health assessment!",
        "how does this work": "PetPal uses a machine learning model trained on pet disease data. Select your pet type → choose the symptoms your pet is showing → get an instant AI diagnosis with suggestions! 🤖🐾",
        "how to use": "Simple steps:\n1️⃣ Select your pet type (Dog, Cat, Bird, etc.)\n2️⃣ Check the symptoms your pet is showing\n3️⃣ Click 'Diagnose' to get results!\n\nThe more symptoms you select, the more accurate the diagnosis.",
        
        # Emergency
        "emergency": "🚨 PET EMERGENCY TIPS:\n• Stay calm — your pet needs you focused\n• Call your vet or nearest emergency animal clinic immediately\n• Do NOT give human medications\n• Keep the animal warm and still\n• For bleeding: apply gentle pressure with clean cloth\n📞 Always have your vet's number saved!",
        "urgent": "If this is urgent, please contact your vet immediately! For life-threatening signs like difficulty breathing, seizures, or unconsciousness, go to an emergency animal hospital NOW. 🏥",
        
        # Vaccination
        "vaccine": "💉 Vaccination is crucial!\n• Dogs: Rabies, DHPP (Distemper, Hepatitis, Parvo, Parainfluenza), Bordetella\n• Cats: FVRCP, Rabies, FeLV\n• Rabbits: RHDV2 (in some regions)\n• Birds: Polyomavirus vaccine available\n\nAsk your vet for a vaccination schedule tailored to your pet!",
        "vaccination": "💉 Vaccines protect your pet from deadly diseases. Puppies and kittens need a series of vaccines starting at 6-8 weeks. Adults need annual boosters. Always consult your vet for the right schedule!",
        
        # Diet
        "diet": "🥗 Pet Nutrition Basics:\n• Dogs & Cats: High-protein, species-appropriate diet\n• Birds: Pellets + fresh fruits & veggies (no avocado!)\n• Rabbits: 80% hay, 10% leafy greens, 5% pellets\n• Fish: Varied diet matched to species\n• Avoid: Chocolate, onions, grapes, xylitol for dogs/cats",
        "food": "🍖 General feeding tips:\n• Always provide fresh water\n• Feed age-appropriate food (puppy/kitten/adult/senior)\n• Avoid human food — many are toxic to pets\n• Measure portions to prevent obesity\n• Consult vet for special dietary needs",
        
        # Common diseases
        "parvovirus": "🦠 Canine Parvovirus is a life-threatening disease in dogs, especially puppies. Symptoms include bloody diarrhea, vomiting, and lethargy. Seek emergency vet care immediately and ensure your dog is vaccinated!",
        "parvo": "🦠 Parvo is a deadly viral disease in dogs. Symptoms: bloody diarrhea, vomiting, severe lethargy. It's an EMERGENCY — rush to vet immediately. Vaccination is the best protection!",
        "distemper": "Canine Distemper affects dogs' respiratory, GI, and nervous systems. Signs include fever, discharge, coughing, and even seizures. There's no cure — vaccination and supportive care are key. See a vet immediately if suspected.",
        "rabies": "🚨 Rabies is fatal and a public health concern. Signs include aggression, excessive drooling, and paralysis. Vaccination is legally required in many regions. If bitten by a potentially rabid animal, seek medical care IMMEDIATELY.",
        "ringworm": "Ringworm is a fungal infection (not a worm!) that causes circular patches of hair loss. It can spread to humans! Treatment involves antifungal medication and medicated shampoos. See your vet for proper diagnosis.",
        
        # Symptoms
        "vomiting": "🤢 Occasional vomiting may be minor, but frequent/severe vomiting needs vet attention. Possible causes: dietary indiscretion, infections, parasites, or organ disease. Watch for blood in vomit — that's an emergency!",
        "diarrhea": "Diarrhea lasting more than 24 hours, or with blood, requires a vet visit. Causes include dietary changes, infections, or parasites. Keep your pet hydrated and offer bland food (boiled chicken + rice for dogs/cats).",
        "lethargy": "Lethargy (unusual tiredness) can signal many conditions — from minor illness to serious disease. If your pet is unusually inactive for more than a day, has other symptoms, or won't eat, see a vet.",
        "itching": "Excessive itching could mean allergies, fleas, mites, or skin infection. Check for fleas (tiny black specks in fur), redness, or hair loss. A vet can identify the cause and recommend treatment.",
        "fever": "Signs of fever in pets: warm ears, shivering, lethargy, loss of appetite. Don't use human fever reducers — they can be toxic! Normal temps: Dogs/Cats: 101-102.5°F. See a vet if fever persists.",
        
        # Vet visits
        "vet": "🏥 Regular vet visits are essential!\n• Puppies/Kittens: Monthly until 4 months\n• Adults: Annual check-ups\n• Seniors (7+ years): Every 6 months\n• Any time you notice concerning symptoms!\n\nEarly detection saves lives and money.",
        "how often": "It depends on age and health:\n• Young pets: Monthly until vaccinations are complete\n• Healthy adults: Once a year\n• Senior pets: Every 6 months\n• Sick or chronic condition pets: As advised by vet",
        
        # Parasites
        "fleas": "🦟 Fleas cause itching, hair loss, and can transmit tapeworms. Use vet-recommended flea prevention monthly. Treat ALL pets in the home and the environment (bedding, carpet). Consult your vet for the best product.",
        "ticks": "🕷️ Ticks can transmit Lyme disease and other serious illnesses. Remove embedded ticks carefully with tweezers close to the skin. Use tick preventatives and check pets after outdoor activity.",
        "worms": "🪱 Common worms: roundworms, hookworms, tapeworms, heartworms. Symptoms vary but include pot belly, weight loss, scooting, or no symptoms. Regular deworming and heartworm prevention are essential. Vet can confirm via stool test.",
        
        # Grooming
        "grooming": "🛁 Regular grooming keeps pets healthy!\n• Dogs: Brush 2-3x/week, bathe monthly\n• Cats: They self-groom but brush long-haired breeds daily\n• Nails: Trim every 3-4 weeks\n• Ears: Check weekly for discharge or odor\n• Teeth: Brush daily or use dental treats",
        
        # Default responses
        "thank": "You're welcome! 🐾 Take good care of your furry (or feathered or finned!) friend. Don't hesitate to use our Diagnosis Tool or ask more questions anytime!",
        "thanks": "Happy to help! 😊 Remember — when in doubt, always consult a professional vet. Your pet's health is top priority! 🐾",
        "bye": "Goodbye! 👋 Take care of your beloved pet, and come back anytime you have questions. Stay pawsome! 🐾",
        "goodbye": "See you soon! 🐾 Don't forget — regular vet check-ups and lots of love keep your pet healthy and happy!",
    }

    # Find best match
    best_match = None
    for key in responses:
        if key in message:
            if best_match is None or len(key) > len(best_match):
                best_match = key

    if best_match:
        return jsonify({"response": responses[best_match]})

    # Context-aware fallback
    if any(word in message for word in ["sick", "ill", "disease", "diagnos"]):
        return jsonify({"response": "For accurate diagnosis, please use our Diagnosis Tool above! Select your pet type and the symptoms you've noticed. 🔍 If it's an emergency, contact your vet immediately."})
    
    if any(word in message for word in ["help", "?"]):
        return jsonify({"response": "I'm here to help! 🐾 You can ask me about:\n• Common pet diseases\n• Symptoms to watch for\n• Vaccination schedules\n• Diet and nutrition\n• When to see a vet\n\nOr use our AI Diagnosis Tool above for a full assessment!"})

    return jsonify({"response": f"That's a great question! 🤔 I'm still learning, but I recommend consulting your vet for specific concerns. You can also use our Diagnosis Tool above for symptom-based assessment. Is there anything else I can help with? 🐾"})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
