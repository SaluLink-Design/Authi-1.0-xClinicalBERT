from flask import Flask, request, jsonify  # pyright: ignore[reportMissingImports]  # pyright: ignore[reportMissingImports]
from flask_cors import CORS  # pyright: ignore[reportMissingModuleSource]
import pandas as pd  # pyright: ignore[reportMissingImports]
import re
import torch
from transformers import AutoTokenizer, AutoModelForMaskedLM
import os

app = Flask(__name__)
CORS(app)

# Initialize model and tokenizer
print("Loading ClinicalBERT model...")
model_name = "emilyalsentzer/Bio_ClinicalBERT"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForMaskedLM.from_pretrained(model_name)
model.eval()
print("Model loaded successfully!")

# Define target conditions
target_conditions = [
    'Cardiac Failure',
    'Hypertension',
    'Diabetes insipidus',
    'Diabetes mellitus type 1',
    'Diabetes mellitus type 2'
]

# Load and process data
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_data():
    """Load and process all CSV files"""
    print("Loading CSV files...")
    
    # Load conditions
    conditions_df = pd.read_csv(os.path.join(BASE_DIR, 'Cardiovascular and Endocrine Conditions.csv'))
    conditions_df.columns = conditions_df.columns.str.strip().str.replace(' ', '_').str.replace('-', '_').str.upper()
    
    condition_lookup = {}
    for condition in conditions_df['CHRONIC_CONDITIONS'].unique():
        condition_data = conditions_df[conditions_df['CHRONIC_CONDITIONS'] == condition]
        condition_lookup[condition] = {
            'icd_codes': condition_data['ICD_C0DE'].tolist(),
            'descriptions': condition_data['ICD_CODE_DESCRIPTION'].tolist()
        }
    
    # Load treatments
    treatments_df = pd.read_csv(os.path.join(BASE_DIR, 'Cardiovascular and Endocrine Treatments.csv'))
    sub_headers_row = treatments_df.iloc[0]
    
    new_column_names = ['CONDITION']
    
    def clean_header_part(s):
        return str(s).strip().replace(' ', '_').replace('-', '_').upper().replace('.', '')
    
    for i in range(1, len(treatments_df.columns)):
        original_col_name = treatments_df.columns[i]
        sub_header_value = sub_headers_row[i]
        
        if 'DIAGNOSTIC BASKET' in original_col_name:
            basket_prefix = 'DIAGNOSTIC_BASKET'
        elif 'ONGOING MANAGEMENT BASKET' in original_col_name:
            basket_prefix = 'ONGOING_MANAGEMENT_BASKET'
        else:
            basket_prefix = clean_header_part(original_col_name)
        
        cleaned_sub_header_value = clean_header_part(sub_header_value)
        
        if cleaned_sub_header_value == 'NAN':
            new_column_names.append(basket_prefix)
        else:
            new_column_names.append(f"{basket_prefix}_{cleaned_sub_header_value}")
    
    treatments_df.columns = new_column_names
    treatments_df = treatments_df[1:].reset_index(drop=True)
    treatments_df['CONDITION'] = treatments_df['CONDITION'].ffill()
    
    treatment_lookup = {}
    for condition in treatments_df['CONDITION'].unique():
        condition_df = treatments_df[treatments_df['CONDITION'] == condition]
        
        diagnostic_basket_list = []
        ongoing_management_basket_list = []
        num_specialists_covered = None
        
        for index, row in condition_df.iterrows():
            diag_desc = row['DIAGNOSTIC_BASKET_PROCEDURE_OR_TEST_DESCRIPTION']
            if pd.notna(diag_desc):
                diagnostic_basket_list.append({
                    'procedure_description': diag_desc.strip(),
                    'procedure_code': str(row['DIAGNOSTIC_BASKET_PROCEDURE_OR_TEST_CODE']).strip() if pd.notna(row['DIAGNOSTIC_BASKET_PROCEDURE_OR_TEST_CODE']) else None,
                    'num_procedures': str(row['DIAGNOSTIC_BASKET_NUMBER_OF_PROCEDURES_OR_TESTS_WE_COVER']).strip() if pd.notna(row['DIAGNOSTIC_BASKET_NUMBER_OF_PROCEDURES_OR_TESTS_WE_COVER']) else None
                })
            
            ongoing_desc = row['ONGOING_MANAGEMENT_BASKET_PROCEDURE_OR_TEST_DESCRIPTION']
            if pd.notna(ongoing_desc):
                ongoing_management_basket_list.append({
                    'procedure_description': ongoing_desc.strip(),
                    'procedure_code': str(row['ONGOING_MANAGEMENT_BASKET_PROCEDURE_OR_TEST_CODE']).strip() if pd.notna(row['ONGOING_MANAGEMENT_BASKET_PROCEDURE_OR_TEST_CODE']) else None,
                    'num_procedures': str(row['ONGOING_MANAGEMENT_BASKET_NUMBER_OF_PROCEDURES_OR_TESTS_WE_COVER']).strip() if pd.notna(row['ONGOING_MANAGEMENT_BASKET_NUMBER_OF_PROCEDURES_OR_TESTS_WE_COVER']) else None
                })
            
            if pd.notna(row['ONGOING_MANAGEMENT_BASKET_NUMBER_OF_SPECIALISTS_WE_COVER_EACH_YEAR']) and num_specialists_covered is None:
                num_specialists_covered = str(row['ONGOING_MANAGEMENT_BASKET_NUMBER_OF_SPECIALISTS_WE_COVER_EACH_YEAR']).strip()
        
        treatment_lookup[condition] = {
            'diagnostic_basket': diagnostic_basket_list,
            'ongoing_management_basket': ongoing_management_basket_list,
            'num_specialists_covered': num_specialists_covered
        }
    
    # Load medicines
    medicine_df = pd.read_csv(os.path.join(BASE_DIR, 'Cardiovascular and Endocrine Medicine.csv'))
    medicine_df.columns = medicine_df.columns.str.strip().str.replace(' ', '_').str.replace('-', '_').str.upper()
    
    medicine_lookup = {}
    for condition in medicine_df['CHRONIC_DISEASE_LIST_CONDITION'].unique():
        condition_medicine_df = medicine_df[medicine_df['CHRONIC_DISEASE_LIST_CONDITION'] == condition]
        medicine_details_list = []
        for index, row in condition_medicine_df.iterrows():
            medicine_details_list.append({
                'cda_core_priority_saver': row['CDA_FOR_CORE,_PRIORITY_AND_SAVER_PLANS'].strip() if pd.notna(row['CDA_FOR_CORE,_PRIORITY_AND_SAVER_PLANS']) else None,
                'cda_executive_comprehensive': row['CDA_FOR_EXECUTIVE_AND_COMPREHENSIVE_PLANS'].strip() if pd.notna(row['CDA_FOR_EXECUTIVE_AND_COMPREHENSIVE_PLANS']) else None,
                'medicine_class': row['MEDICINE_CLASS'].strip() if pd.notna(row['MEDICINE_CLASS']) else None,
                'active_ingredient': row['ACTIVE_INGREDIENT'].strip() if pd.notna(row['ACTIVE_INGREDIENT']) else None,
                'medicine_name_and_strength': row['MEDICINE_NAME_AND_STRENGTH'].strip() if pd.notna(row['MEDICINE_NAME_AND_STRENGTH']) else None
            })
        medicine_lookup[condition] = medicine_details_list
    
    print("Data loaded successfully!")
    return condition_lookup, treatment_lookup, medicine_lookup

# Load data on startup
condition_lookup, treatment_lookup, medicine_lookup = load_data()

# Compile medical terms set
def normalize_term(term):
    if pd.isna(term) or term is None:
        return None
    normalized = re.sub(r'[^a-zA-Z0-9\s]', '', str(term)).strip().lower()
    normalized = ' '.join(normalized.split())
    if normalized == 'nan' or normalized == '':
        return None
    return normalized

medical_terms_set = set()

for cond in target_conditions:
    normalized_cond = normalize_term(cond)
    if normalized_cond:
        medical_terms_set.add(normalized_cond)

for condition, data in condition_lookup.items():
    normalized_cond_name = normalize_term(condition)
    if normalized_cond_name:
        medical_terms_set.add(normalized_cond_name)
    for desc in data.get('descriptions', []):
        normalized_desc = normalize_term(desc)
        if normalized_desc:
            medical_terms_set.add(normalized_desc)

for condition, data in treatment_lookup.items():
    for basket_type in ['diagnostic_basket', 'ongoing_management_basket']:
        for item in data.get(basket_type, []):
            desc = item.get('procedure_description')
            normalized_desc = normalize_term(desc)
            if normalized_desc:
                medical_terms_set.add(normalized_desc)

for condition, details_list in medicine_lookup.items():
    for item in details_list:
        for key in ['medicine_class', 'active_ingredient', 'medicine_name_and_strength']:
            term = item.get(key)
            normalized_term = normalize_term(term)
            if normalized_term:
                medical_terms_set.add(normalized_term)

# Expand set with individual words
initial_terms_for_expansion = list(medical_terms_set)
for term in initial_terms_for_expansion:
    if ' ' in term:
        for word in term.split():
            normalized_word = normalize_term(word)
            if normalized_word and normalized_word not in medical_terms_set:
                medical_terms_set.add(normalized_word)

print(f"Medical terms set compiled with {len(medical_terms_set)} unique terms.")

# Define functions
def fill_mask(text, top_k=5):
    inputs = tokenizer(text, return_tensors="pt")
    mask_token_index = torch.where(inputs["input_ids"] == tokenizer.mask_token_id)[1]
    
    with torch.no_grad():
        logits = model(**inputs).logits
    
    mask_token_logits = logits[0, mask_token_index, :]
    top_tokens = torch.topk(mask_token_logits, top_k, dim=1).indices[0].tolist()
    
    predicted_words_list = []
    for token in top_tokens:
        word = tokenizer.decode([token]).strip()
        predicted_words_list.append(word)
    
    return predicted_words_list

def identify_keywords(clinical_note):
    identified_keywords = set()
    cleaned_note_for_tokenization = re.sub(r'[^a-zA-Z0-9\s]', ' ', clinical_note).lower()
    words = cleaned_note_for_tokenization.split()
    
    for n in range(1, 4):
        for i in range(len(words) - n + 1):
            ngram_parts = words[i : i + n]
            current_ngram = ' '.join(ngram_parts)
            normalized_ngram = normalize_term(current_ngram)
            
            if normalized_ngram and normalized_ngram in medical_terms_set:
                identified_keywords.add(current_ngram)
    
    return list(identified_keywords)

def analyze_note_with_clinicalbert(clinical_note):
    suggested_terms = set()
    cleaned_note_for_split = re.sub(r'[^a-zA-Z0-9\s]', ' ', clinical_note).lower()
    words = cleaned_note_for_split.split()
    
    for i in range(len(words)):
        current_word_candidate = words[i]
        
        if len(current_word_candidate) <= 1 or current_word_candidate in tokenizer.all_special_tokens:
            continue
        
        masked_sentence_parts = words[:i] + ['[MASK]'] + words[i+1:]
        masked_sentence = " ".join(masked_sentence_parts)
        
        predicted_words = fill_mask(masked_sentence, top_k=5)
        
        for filled_word in predicted_words:
            normalized_predicted_word = normalize_term(filled_word)
            
            if normalized_predicted_word and normalized_predicted_word in medical_terms_set:
                suggested_terms.add(normalized_predicted_word)
    
    return list(suggested_terms)

def authi_1_0_report(condition_name, clinical_note=None):
    report = {
        'condition_name': condition_name,
        'icd_codes_details': 'Not available',
        'treatment_protocols': 'Not available',
        'medicine_details': 'Not available'
    }
    
    if clinical_note:
        explicit_keywords = identify_keywords(clinical_note)
        clinicalbert_suggestions = analyze_note_with_clinicalbert(clinical_note)
        report['explicit_keywords_from_note'] = explicit_keywords
        report['clinicalbert_suggested_terms'] = clinicalbert_suggestions
    else:
        report['explicit_keywords_from_note'] = 'No clinical note provided for analysis.'
        report['clinicalbert_suggested_terms'] = 'No clinical note provided for analysis.'
    
    condition_data = condition_lookup.get(condition_name)
    if condition_data:
        report['icd_codes_details'] = {
            'icd_codes': condition_data.get('icd_codes', []),
            'descriptions': condition_data.get('descriptions', [])
        }
    else:
        report['icd_codes_details'] = f"ICD codes and descriptions not found for '{condition_name}'."
    
    treatment_data = treatment_lookup.get(condition_name)
    if treatment_data:
        report['treatment_protocols'] = {
            'diagnostic_basket': treatment_data.get('diagnostic_basket', []),
            'ongoing_management_basket': treatment_data.get('ongoing_management_basket', []),
            'num_specialists_covered': treatment_data.get('num_specialists_covered', 'Not specified')
        }
    else:
        report['treatment_protocols'] = f"Treatment protocols not found for '{condition_name}'."
    
    medicine_data = medicine_lookup.get(condition_name)
    if medicine_data:
        report['medicine_details'] = medicine_data
    else:
        report['medicine_details'] = f"Medicine details not found for '{condition_name}'."
    
    return report

# API Routes
@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        clinical_note = data.get('clinical_note', '')
        
        if not clinical_note:
            return jsonify({'error': 'Clinical note is required'}), 400
        
        explicit_keywords = identify_keywords(clinical_note)
        clinicalbert_suggestions = analyze_note_with_clinicalbert(clinical_note)
        
        return jsonify({
            'explicit_keywords_from_note': explicit_keywords,
            'clinicalbert_suggested_terms': clinicalbert_suggestions
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/report', methods=['POST'])
def report():
    try:
        data = request.json
        condition_name = data.get('condition_name', '')
        clinical_note = data.get('clinical_note', None)
        
        if not condition_name:
            return jsonify({'error': 'Condition name is required'}), 400
        
        report = authi_1_0_report(condition_name, clinical_note)
        return jsonify(report)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/conditions', methods=['GET'])
def get_conditions():
    return jsonify({'conditions': target_conditions})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model_loaded': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

