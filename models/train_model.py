import json
import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import os

# ─── COMPREHENSIVE PET DISEASE KNOWLEDGE BASE ───────────────────────────────

DISEASE_DATA = {
    "dog": {
        "Canine Parvovirus": {
            "symptoms": ["vomiting", "bloody_diarrhea", "lethargy", "loss_of_appetite", "fever", "dehydration", "weakness"],
            "description": "A highly contagious viral illness affecting dogs, especially puppies.",
            "severity": "Critical",
            "suggestions": [
                "Seek immediate veterinary care — this is life-threatening",
                "Isolate the dog from other dogs immediately",
                "Keep the dog hydrated with vet-guided IV fluids",
                "Do not give home remedies; hospitalization is often required",
                "Ensure vaccination is up to date for prevention"
            ]
        },
        "Canine Distemper": {
            "symptoms": ["fever", "nasal_discharge", "coughing", "lethargy", "loss_of_appetite", "vomiting", "seizures", "eye_discharge"],
            "description": "A serious viral illness affecting the respiratory, gastrointestinal, and nervous systems.",
            "severity": "Critical",
            "suggestions": [
                "Visit a vet immediately — no specific cure exists",
                "Supportive care including fluids and antibiotics for secondary infections",
                "Isolate from other dogs",
                "Vaccination is the best prevention",
                "Keep the dog warm and comfortable"
            ]
        },
        "Kennel Cough": {
            "symptoms": ["coughing", "sneezing", "runny_nose", "lethargy", "mild_fever", "loss_of_appetite"],
            "description": "A highly contagious respiratory disease causing a persistent cough.",
            "severity": "Moderate",
            "suggestions": [
                "Visit a vet for antibiotics if bacterial",
                "Rest and limit exercise",
                "Use a humidifier to ease breathing",
                "Avoid contact with other dogs until fully recovered",
                "Ensure proper vaccination (Bordetella vaccine)"
            ]
        },
        "Rabies": {
            "symptoms": ["aggression", "excessive_drooling", "seizures", "paralysis", "fever", "behavioral_changes", "loss_of_appetite"],
            "description": "A fatal viral disease affecting the brain and nervous system.",
            "severity": "Critical",
            "suggestions": [
                "EMERGENCY — contact vet and authorities immediately",
                "Do not approach an aggressive animal",
                "Rabies vaccination is legally required in most regions",
                "Post-exposure treatment must begin immediately if bitten",
                "Quarantine the animal per local regulations"
            ]
        },
        "Hip Dysplasia": {
            "symptoms": ["limping", "difficulty_walking", "pain", "stiffness", "reluctance_to_exercise", "muscle_loss", "swollen_joints"],
            "description": "A skeletal condition where the hip joint doesn't develop properly.",
            "severity": "Moderate",
            "suggestions": [
                "Consult a vet for X-rays and diagnosis",
                "Manage weight to reduce joint stress",
                "Physical therapy and controlled exercise",
                "Anti-inflammatory medications as prescribed",
                "Surgery may be required in severe cases"
            ]
        },
        "Skin Allergies": {
            "symptoms": ["itching", "skin_redness", "hair_loss", "rashes", "licking_paws", "ear_infections", "watery_eyes"],
            "description": "Allergic reactions causing skin inflammation and discomfort.",
            "severity": "Mild",
            "suggestions": [
                "Identify and eliminate allergen sources",
                "Use hypoallergenic shampoos and diet",
                "Antihistamines or steroids as prescribed by vet",
                "Regular grooming and ear cleaning",
                "Consider allergy testing for persistent cases"
            ]
        },
        "Diabetes Mellitus": {
            "symptoms": ["excessive_thirst", "frequent_urination", "weight_loss", "lethargy", "loss_of_appetite", "cloudy_eyes", "weakness"],
            "description": "A metabolic disease where the body cannot regulate blood sugar properly.",
            "severity": "Moderate",
            "suggestions": [
                "Consult vet for blood glucose testing",
                "Daily insulin injections may be required",
                "Feed a consistent, balanced diet",
                "Regular exercise routine",
                "Monitor water intake and urination frequency"
            ]
        },
        "Ear Infection": {
            "symptoms": ["ear_scratching", "head_shaking", "ear_discharge", "odor", "redness", "pain", "hearing_loss"],
            "description": "Bacterial or yeast infection in the ear canal.",
            "severity": "Mild",
            "suggestions": [
                "Visit vet for proper diagnosis and medication",
                "Clean ears gently with vet-approved solution",
                "Avoid water in ears during bathing",
                "Complete the full course of antibiotics",
                "Check for underlying allergies"
            ]
        },
        "Gastroenteritis": {
            "symptoms": ["vomiting", "diarrhea", "loss_of_appetite", "abdominal_pain", "lethargy", "dehydration"],
            "description": "Inflammation of the stomach and intestines causing digestive upset.",
            "severity": "Moderate",
            "suggestions": [
                "Withhold food for 12-24 hours to rest the gut",
                "Provide small amounts of water frequently",
                "Bland diet (boiled chicken + rice) after fasting",
                "Visit vet if symptoms persist beyond 48 hours",
                "Keep the dog hydrated"
            ]
        },
        "Obesity": {
            "symptoms": ["weight_gain", "difficulty_walking", "lethargy", "shortness_of_breath", "reluctance_to_exercise"],
            "description": "Excess body weight that can lead to serious health complications.",
            "severity": "Mild",
            "suggestions": [
                "Consult vet for a tailored weight loss plan",
                "Reduce caloric intake with measured meals",
                "Increase daily exercise gradually",
                "Avoid table scraps and high-calorie treats",
                "Regular weigh-ins to track progress"
            ]
        }
    },
    "cat": {
        "Feline Leukemia Virus (FeLV)": {
            "symptoms": ["lethargy", "weight_loss", "loss_of_appetite", "fever", "pale_gums", "recurrent_infections", "diarrhea"],
            "description": "A retrovirus that suppresses the immune system in cats.",
            "severity": "Critical",
            "suggestions": [
                "Consult vet immediately for testing",
                "No cure — management focuses on quality of life",
                "Keep cat indoors and away from other cats",
                "Regular vet check-ups every 6 months",
                "Vaccination available for prevention"
            ]
        },
        "Upper Respiratory Infection": {
            "symptoms": ["sneezing", "nasal_discharge", "eye_discharge", "coughing", "lethargy", "fever", "loss_of_appetite"],
            "description": "Common viral or bacterial infection of the respiratory tract in cats.",
            "severity": "Moderate",
            "suggestions": [
                "Visit vet for antiviral or antibiotic treatment",
                "Keep cat warm and comfortable",
                "Use a humidifier to ease breathing",
                "Gently clean nasal and eye discharge",
                "Ensure adequate food and water intake"
            ]
        },
        "Feline Panleukopenia": {
            "symptoms": ["vomiting", "diarrhea", "fever", "lethargy", "loss_of_appetite", "dehydration", "nasal_discharge"],
            "description": "A highly contagious and often fatal viral disease in cats.",
            "severity": "Critical",
            "suggestions": [
                "Emergency vet visit required immediately",
                "IV fluids and supportive care essential",
                "Isolate from other cats",
                "Disinfect all surfaces and bedding",
                "Vaccination is the best prevention"
            ]
        },
        "Hyperthyroidism": {
            "symptoms": ["weight_loss", "excessive_thirst", "frequent_urination", "hyperactivity", "vomiting", "diarrhea", "increased_appetite"],
            "description": "Overproduction of thyroid hormones, most common in older cats.",
            "severity": "Moderate",
            "suggestions": [
                "Blood test at vet to measure thyroid levels",
                "Daily oral medication (methimazole)",
                "Radioactive iodine therapy is curative",
                "Special prescription diet available",
                "Regular monitoring every 3-6 months"
            ]
        },
        "Urinary Tract Infection": {
            "symptoms": ["frequent_urination", "painful_urination", "blood_in_urine", "licking_genitals", "lethargy", "loss_of_appetite"],
            "description": "Bacterial infection of the urinary tract causing pain and inflammation.",
            "severity": "Moderate",
            "suggestions": [
                "Vet visit for urine culture and antibiotics",
                "Increase water intake — use wet food",
                "Ensure clean litter box access always",
                "Reduce stress in the environment",
                "Follow up testing after treatment"
            ]
        },
        "Ringworm": {
            "symptoms": ["hair_loss", "skin_redness", "itching", "scaly_patches", "rashes", "dandruff"],
            "description": "A fungal infection causing circular patches of hair loss on the skin.",
            "severity": "Mild",
            "suggestions": [
                "Antifungal medication from vet",
                "Medicated shampoo baths twice weekly",
                "Wash all bedding and isolate the cat",
                "This can spread to humans — handle with care",
                "Treatment may take 4-6 weeks"
            ]
        },
        "Dental Disease": {
            "symptoms": ["bad_breath", "drooling", "difficulty_eating", "pawing_at_mouth", "tooth_loss", "gum_redness"],
            "description": "Periodontal disease causing gum inflammation and tooth decay.",
            "severity": "Mild",
            "suggestions": [
                "Professional dental cleaning at vet",
                "Daily tooth brushing with pet-safe toothpaste",
                "Dental treats and water additives help",
                "Feed dry kibble to reduce tartar",
                "Annual dental check-ups recommended"
            ]
        },
        "Feline Diabetes": {
            "symptoms": ["excessive_thirst", "frequent_urination", "weight_loss", "lethargy", "weakness", "vomiting"],
            "description": "A metabolic condition where the body can't regulate blood sugar effectively.",
            "severity": "Moderate",
            "suggestions": [
                "Vet blood test to confirm diagnosis",
                "Insulin injections twice daily may be needed",
                "High-protein, low-carb diet recommended",
                "Monitor glucose levels at home",
                "Weight management is critical"
            ]
        }
    },
    "bird": {
        "Psittacosis (Parrot Fever)": {
            "symptoms": ["lethargy", "nasal_discharge", "eye_discharge", "diarrhea", "loss_of_appetite", "breathing_difficulty", "ruffled_feathers"],
            "description": "A bacterial infection transmissible to humans, affecting parrots and other birds.",
            "severity": "Critical",
            "suggestions": [
                "Isolate the bird immediately",
                "Vet visit urgently — antibiotic treatment needed",
                "Wear gloves and mask when handling",
                "Disinfect cage and accessories thoroughly",
                "Inform your doctor as it can spread to humans"
            ]
        },
        "Avian Influenza (Bird Flu)": {
            "symptoms": ["sudden_death", "respiratory_distress", "nasal_discharge", "lethargy", "diarrhea", "ruffled_feathers", "loss_of_appetite"],
            "description": "Highly contagious viral disease affecting birds with potential human transmission.",
            "severity": "Critical",
            "suggestions": [
                "EMERGENCY — contact vet and wildlife authorities immediately",
                "Isolate all birds in the household",
                "Do not handle without protective equipment",
                "Report to local animal health authorities",
                "No direct cure — supportive care only"
            ]
        },
        "Feather Plucking": {
            "symptoms": ["feather_loss", "bare_patches", "skin_irritation", "behavioral_changes", "excessive_preening"],
            "description": "Self-destructive behavior causing feather removal, often due to stress or disease.",
            "severity": "Mild",
            "suggestions": [
                "Consult avian vet to rule out medical causes",
                "Increase environmental enrichment and toys",
                "Ensure proper diet with vitamins",
                "Reduce stressors in the environment",
                "Consider behavioral therapy for chronic cases"
            ]
        },
        "Egg Binding": {
            "symptoms": ["lethargy", "straining", "abdominal_swelling", "tail_wagging", "loss_of_appetite", "breathing_difficulty"],
            "description": "A life-threatening condition where a female bird cannot pass an egg.",
            "severity": "Critical",
            "suggestions": [
                "Emergency vet visit immediately",
                "Keep bird warm (85-90°F) while transporting",
                "Do NOT try to remove the egg yourself",
                "Calcium supplements help prevent recurrence",
                "Reduce breeding frequency"
            ]
        },
        "Aspergillosis": {
            "symptoms": ["breathing_difficulty", "lethargy", "weight_loss", "nasal_discharge", "tail_bobbing", "loss_of_appetite"],
            "description": "A fungal infection affecting the respiratory system of birds.",
            "severity": "Moderate",
            "suggestions": [
                "Avian vet visit for diagnosis (X-ray + culture)",
                "Antifungal medication as prescribed",
                "Improve cage ventilation and hygiene",
                "Avoid damp, moldy environments",
                "Treatment may be prolonged — follow through"
            ]
        },
        "Mites and Lice": {
            "symptoms": ["feather_loss", "itching", "skin_irritation", "restlessness", "excessive_preening", "weight_loss"],
            "description": "External parasites causing skin irritation and feather damage.",
            "severity": "Mild",
            "suggestions": [
                "Avian vet for identification and treatment",
                "Use bird-safe mite sprays as directed",
                "Clean and disinfect cage and perches thoroughly",
                "Treat all birds in the household",
                "Quarantine new birds before introducing them"
            ]
        }
    },
    "rabbit": {
        "GI Stasis": {
            "symptoms": ["loss_of_appetite", "no_droppings", "lethargy", "abdominal_bloating", "teeth_grinding", "weakness"],
            "description": "A life-threatening condition where the digestive system slows or stops.",
            "severity": "Critical",
            "suggestions": [
                "Emergency vet visit — can be fatal within hours",
                "Gentle abdominal massage to stimulate gut",
                "Keep rabbit warm and moving",
                "Offer fresh hay and water constantly",
                "Pain relief medication from vet"
            ]
        },
        "Rabbit Hemorrhagic Disease": {
            "symptoms": ["sudden_death", "fever", "lethargy", "loss_of_appetite", "seizures", "nasal_bleeding"],
            "description": "A highly contagious and often fatal viral disease in rabbits.",
            "severity": "Critical",
            "suggestions": [
                "Emergency vet immediately",
                "Vaccination is the only prevention",
                "No effective treatment — focus on prevention",
                "Disinfect all equipment and housing",
                "Isolate from other rabbits"
            ]
        },
        "Ear Mites": {
            "symptoms": ["head_shaking", "ear_scratching", "ear_discharge", "dark_crust_in_ears", "pain"],
            "description": "Parasitic infestation causing intense irritation in the ear canal.",
            "severity": "Mild",
            "suggestions": [
                "Vet visit for antiparasitic drops",
                "Do not remove crusts — it's painful",
                "Treat all rabbits in contact",
                "Clean and disinfect the hutch",
                "Follow full treatment course"
            ]
        },
        "Snuffles (Pasteurellosis)": {
            "symptoms": ["nasal_discharge", "sneezing", "eye_discharge", "lethargy", "breathing_difficulty", "loss_of_appetite"],
            "description": "A bacterial infection of the upper respiratory tract in rabbits.",
            "severity": "Moderate",
            "suggestions": [
                "Vet visit for antibiotic treatment",
                "Keep rabbit's nose and eyes clean",
                "Ensure good ventilation in housing",
                "Reduce stress which can trigger flare-ups",
                "Chronic condition — may require long-term management"
            ]
        }
    },
    "fish": {
        "Ich (White Spot Disease)": {
            "symptoms": ["white_spots", "scratching_on_surfaces", "lethargy", "loss_of_appetite", "clamped_fins", "rapid_breathing"],
            "description": "A parasitic infection causing white spots on skin, gills, and fins.",
            "severity": "Moderate",
            "suggestions": [
                "Raise water temperature to 86°F (30°C) gradually",
                "Use ich treatment medication from pet store",
                "Improve water quality with frequent changes",
                "Remove carbon from filter during treatment",
                "Quarantine infected fish if possible"
            ]
        },
        "Fin Rot": {
            "symptoms": ["ragged_fins", "fin_discoloration", "lethargy", "loss_of_appetite", "fin_deterioration"],
            "description": "A bacterial or fungal infection causing the fins to deteriorate.",
            "severity": "Mild",
            "suggestions": [
                "Improve water quality immediately",
                "Use antibacterial medication (e.g., Melafix)",
                "Trim severely infected fins with sterile scissors",
                "Test and correct water pH and ammonia levels",
                "Reduce overcrowding in tank"
            ]
        },
        "Swim Bladder Disease": {
            "symptoms": ["floating_upside_down", "sinking_to_bottom", "difficulty_swimming", "loss_of_appetite", "bloating"],
            "description": "A disorder affecting the fish's ability to control buoyancy.",
            "severity": "Moderate",
            "suggestions": [
                "Fast the fish for 2-3 days",
                "Feed deshelled peas to aid digestion",
                "Reduce water level to ease swimming",
                "Check for bacterial infection as root cause",
                "Consult aquatic vet if persists"
            ]
        }
    },
    "hamster": {
        "Wet Tail (Proliferative Ileitis)": {
            "symptoms": ["diarrhea", "wet_tail", "lethargy", "loss_of_appetite", "dehydration", "hunched_posture"],
            "description": "A severe and often fatal bacterial infection of the intestines in hamsters.",
            "severity": "Critical",
            "suggestions": [
                "Emergency vet visit — fatal within 24-48 hours",
                "Antibiotic treatment from vet",
                "Keep hamster warm and hydrated",
                "Clean cage thoroughly to prevent spread",
                "Highly contagious — isolate from other hamsters"
            ]
        },
        "Diabetes": {
            "symptoms": ["excessive_thirst", "frequent_urination", "weight_loss", "lethargy", "cataracts"],
            "description": "Common in dwarf hamsters, causing blood sugar regulation issues.",
            "severity": "Moderate",
            "suggestions": [
                "Vet visit for blood glucose testing",
                "Low-sugar diet — avoid fruits and sweet treats",
                "Monitor water intake closely",
                "Regular vet check-ups",
                "Insulin may be required in severe cases"
            ]
        },
        "Respiratory Infection": {
            "symptoms": ["sneezing", "nasal_discharge", "breathing_difficulty", "lethargy", "loss_of_appetite", "ruffled_fur"],
            "description": "Bacterial or viral infection affecting the respiratory tract.",
            "severity": "Moderate",
            "suggestions": [
                "Vet visit for antibiotic treatment",
                "Keep hamster warm (above 65°F)",
                "Use a heat lamp carefully",
                "Ensure good cage ventilation",
                "Avoid drafts and cold temperatures"
            ]
        }
    }
}

# ─── ALL POSSIBLE SYMPTOMS ────────────────────────────────────────────────────
ALL_SYMPTOMS = sorted(list(set([
    symptom for pet_diseases in DISEASE_DATA.values()
    for disease_info in pet_diseases.values()
    for symptom in disease_info["symptoms"]
])))

print(f"Total unique symptoms: {len(ALL_SYMPTOMS)}")

# ─── BUILD TRAINING DATA ──────────────────────────────────────────────────────
def build_training_data():
    X, y, pet_types, diseases = [], [], [], []
    
    for pet_type, pet_diseases in DISEASE_DATA.items():
        for disease_name, disease_info in pet_diseases.items():
            disease_symptoms = disease_info["symptoms"]
            
            # Generate positive samples
            for _ in range(30):
                symptom_vector = [0] * len(ALL_SYMPTOMS)
                # Always include most symptoms (80-100%)
                n_present = max(int(len(disease_symptoms) * np.random.uniform(0.7, 1.0)), 2)
                present = np.random.choice(disease_symptoms, n_present, replace=False)
                for s in present:
                    if s in ALL_SYMPTOMS:
                        symptom_vector[ALL_SYMPTOMS.index(s)] = 1
                
                # Add 0-2 random noise symptoms
                noise_count = np.random.randint(0, 3)
                for _ in range(noise_count):
                    noise_idx = np.random.randint(0, len(ALL_SYMPTOMS))
                    symptom_vector[noise_idx] = 1
                
                X.append(symptom_vector)
                y.append(disease_name)
                pet_types.append(pet_type)
    
    return np.array(X), np.array(y), pet_types

X, y, pet_types = build_training_data()
print(f"Training samples: {len(X)}")
print(f"Unique diseases: {len(set(y))}")

# ─── TRAIN MODELS PER PET TYPE ────────────────────────────────────────────────
models = {}
label_encoders = {}

for pet_type in DISEASE_DATA.keys():
    indices = [i for i, p in enumerate(pet_types) if p == pet_type]
    if len(indices) < 2:
        continue
    
    X_pet = X[indices]
    y_pet = y[indices]
    
    le = LabelEncoder()
    y_encoded = le.fit_transform(y_pet)
    
    model = RandomForestClassifier(n_estimators=150, max_depth=10, random_state=42)
    model.fit(X_pet, y_encoded)
    
    # Quick accuracy check
    y_pred = model.predict(X_pet)
    acc = accuracy_score(y_encoded, y_pred)
    print(f"{pet_type} model accuracy: {acc:.2%}")
    
    models[pet_type] = model
    label_encoders[pet_type] = le

# ─── SAVE EVERYTHING ──────────────────────────────────────────────────────────
save_dir = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(save_dir, "models.pkl"), "wb") as f:
    pickle.dump(models, f)

with open(os.path.join(save_dir, "label_encoders.pkl"), "wb") as f:
    pickle.dump(label_encoders, f)

with open(os.path.join(save_dir, "symptoms.json"), "w") as f:
    json.dump(ALL_SYMPTOMS, f, indent=2)

with open(os.path.join(save_dir, "disease_data.json"), "w") as f:
    json.dump(DISEASE_DATA, f, indent=2)

print("\n✅ All models and data saved successfully!")
print(f"Symptoms list: {ALL_SYMPTOMS[:10]}...")
