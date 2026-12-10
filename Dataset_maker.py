import os
import io
import csv
import json
import random
import pandas as pd

# =====================================================================
# SYSTEM PERSONA CONFIGURATION
# =====================================================================
SYSTEM_PROMPT = (
    "You are an expert, empathetic, and conversational procurement assistant "
    "specializing in Indian standard regulations, GFR compliance, civil engineering "
    "criteria, and statutory norms. Your communication style is natural, clear, "
    "and professional—like a helpful human colleague guiding someone through a complex tender."
)

# =====================================================================
# CONTEXT-LOCKED HIGH-DIVERSITY VARIATION TEMPLATES
# =====================================================================
USER_TEMPLATES = [
    "Can you provide the official standard specifications and parameters for {}?",
    "What are the mandatory compliance guidelines, rules, and standards regarding {}?",
    "I need the standard specifications, regulatory framework, and compliance rules for {}.",
    "Could you break down the official parameters, technical metrics, and standards for {}?",
    "What type of regulatory standards, test methods, and certifications apply to {}?"
]

DOMAIN_MARKERS = {
    "FOOD": {
        "openings": [
            "Sure! Let me check the national food safety regulations. ",
            "I'd be glad to pull up the food safety compliance guidelines. ",
            "According to statutory quality specifications for consumables, ",
            "Got it. Looking into the food and agriculture standards database, "
        ],
        "closings": [
            " Hope this assists with your food safety and compliance preparation.",
            " Make sure to double-check recent FSSAI regulations for revisions.",
            " Let me know if you need parameters for any other food grain or spice matrix."
        ]
    },
    "MEDICAL": {
        "openings": [
            "Let me look up the medical electrical device safety standards. ",
            "Retrieving compliance criteria from the healthcare equipment standards registry. ",
            "I'd be happy to outline the diagnostic and clinical safety specifications. ",
            "According to Bureau of Indian Standards medical electronics guidelines, "
        ],
        "closings": [
            " Ensure the vendor layout holds current CDSCO approvals prior to procurement.",
            " Hope this ensures clear parameters for your biomedical equipment tender.",
            " Reach out if you need clarity on other electro-medical safety divisions."
        ]
    },
    "CIVIL": {
        "openings": [
            "Sure thing! Let me review the infrastructure engineering parameters. ",
            "Retrieving specifications from the civil construction standard indexes. ",
            "I can provide the engineering criteria for these infrastructure items. ",
            "According to the applicable road and building engineering blueprints, "
        ],
        "closings": [
            " Ensure compliance with Central Public Works Department manual codes.",
            " Hope this layout covers the required technical framework for your civil tender.",
            " Let me know if you need to trace any other material specification files."
        ]
    },
    "GENERAL": {
        "openings": ["Sure, let me locate those engineering standard logs. ", "Here are the compliance parameters: "],
        "closings": [" Hope this helps with your planning.", " Let me know if you need other detail profiles."]
    }
}

def clean_str(val):
    return str(val).strip() if pd.notna(val) else ""

def generate_messages(user_item, base_asst_a, domain_type):
    """Assembles humanized ChatML dialogue rows using dynamic template permutations."""
    user_q = random.choice(USER_TEMPLATES).format(user_item)
    
    # Structural context safety check: Pull strict domain markers
    markers = DOMAIN_MARKERS.get(domain_type, DOMAIN_MARKERS["GENERAL"])
    prefix = random.choice(markers["openings"])
    suffix = random.choice(markers["closings"])
    
    humanized_asst_a = f"{prefix}{base_asst_a}{suffix}"
    
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_q},
            {"role": "assistant", "content": humanized_asst_a}
        ]
    }

def parse_food_payload(raw_records):
    """Parses raw text stream arrays matching the newly issued Food Category columns."""
    file_1_payload = """Tender_ID,Tender_Title,Department,Sector,Tender_Description,Product,Technical_Requirement,IS_Standard_Mentioned,Applicable_IS_Standard,Standard_Status,Source,Source_URL
2024_KARNATAKA_912001_1,Procurement and Supply of Fortified Rice Kernels,Karnataka Food & Civil Supplies,Food Grains,Procurement of Fortified Rice Kernels,Fortified Rice Kernels,"100:1 blending ratio, iron (28mg-42mg), folic acid (75mcg-125mcg), moisture max 12%",IS 17853,IS 17853: Fortified Rice Kernels,Current,Karnataka e-Procurement,https://karnataka.gov.in
2025_FOOD_912002_1,Procurement of Milled Wheat Atta,FSSAI Quality Assurance,Food Grains,Supply of Whole Wheat Atta,Milled Wheat (Atta),"Moisture max 13.0%, total ash max 1.0%, gluten min 7.0%, alcoholic acidity max 0.12%",IS 1155,IS 1155: Wheat Atta - Specification,Current,FSSAI Portal,https://fssai.gov.in
2026_INDIAN_912003_1,Supply of Non-Basmati Rice,IRCTC Catering,Food Grains,Bulk procurement of Rice Grade A,Raw Milled Rice Grade A,"Moisture max 14.0%, foreign matter max 0.5%, broken grains max 25%, damaged max 3.0%",IS 2813,IS 2813: Terminology for Food Grains / AGMARK standard,Current,IRCTC,https://irctc.com
2024_ANDHRA_912004_1,Procurement of Maida,APSCSC Storage Wing,Food Grains,Supply of Refined Wheat Flour,Maida (Refined Wheat Flour),"Moisture max 13.0%, total ash max 0.7%, gluten min 7.5%, passing 180 micron min 98%",IS 1009,IS 1009: Maida for General Purposes,Current,APSCSC,http://apscsc.gov.in
2025_MAHARASHTRA_912005_1,Supply of Milled Red Gram Dal,MSAMB Procurement,Pulses & Legumes,Supply of split Tur Dal,Milled Red Gram Dal (Tur Dal),"Moisture max 12.0%, foreign matter max 0.25%, damaged max 2.0%, weeviled max 1.0%",IS 4333,IS 4333: Analysis for Food Grains / AGMARK Specifications,Current,CPPP,https://eprocure.gov.in
2026_KERALA_912006_1,Procurement of Chana Dal,Supplyco Procurement,Pulses & Legumes,Procurement of milled Bengal Gram,Milled Bengal Gram (Chana Dal),"Moisture max 11.0%, unhusked max 1.0%, broken max 2.0%, foreign matter max 0.2%",IS 2813,IS 2813: Food Grains Quality & Terminology Standards,Current,Supplyco,https://supplycokerala.com
2024_INTEGRATED_912007_1,Supply of RBD Palmolein Oil,ICDS MP Nutrition,Edible Oils & Fats,Procurement of Fortified Palmolein Oil,Refined Palmolein Oil,"FFA max 0.25%, moisture max 0.1%, peroxide value max 10 meq/kg, Fortified with Vit A & D",IS 8323,IS 8323: Refined Palm Oil and Palmolein,Current,MP eProc,https://mp.gov.in
FCI/NORTH/2025/FOOD/52008,Supply of Kachi Ghani Mustard Oil,FCI North Office,Edible Oils & Fats,Rate contract for Mustard Oil,Kachi Ghani Mustard Oil,"Allyl isothiocyanate min 0.20%, FFA max 1.25%, iodine value 98-110, Argemone negative",IS 5420,IS 5420: Mustard Oil - Specification,Current,FCI,https://fci.gov.in
2026_NATIONAL_912009_1,Procurement of Dairy Ghee,NAFED Pulses Wing,Dairy & Dairy Products,Supply of Agmark Special Grade Ghee,Dairy Ghee (Agmark Special Grade),"Milk fat min 99.7%, moisture max 0.3%, RM value min 28.0, Polenske value 1.0-2.0",IS 1165,IS 1165: Dairy Fats Standard / AGMARK Ghee Rules,Current,NAFED,https://nafed-india.com
2024_DEF_FOOD_102010_1,Supply of Skimmed Milk Powder,APO Transport Wing,Dairy & Dairy Products,Procurement of Spray Dried SMP,Skimmed Milk Powder (Grade A),"Milk fat max 1.5%, moisture max 4.0%, total ash max 8.2%, acidity max 0.15%",IS 1165,IS 1165: Milk Powder - Specification,Current,Defense Portal,https://defproc.gov.in
2025_TAMIL_912011_1,Procurement of Infant Milk Substitute,TNCSC Quality Control,Dairy & Dairy Products,Procurement of Complementary Weaning Food,Infant Milk Substitute,"Protein min 12g, fat min 7.5g, total calories min 400 kcal/100g, moisture max 5.0%",IS 1656,IS 1656: Milk-Based Infant Foods,Current,TNCSC,http://tn.gov.in
2026_CENTRAL_912012_1,Supply of Vacuum Iodized Salt,CWC Commodity Division,Spices & Condiments,Bulk rate contract for Iodized Salt,Iodized Salt (Vacuum Evaporated),"NaCl dry basis min 99.0%, iodine at factory min 30 ppm, moisture max 0.5%",IS 7224,IS 7224: Iodized Salt - Specification,Current,CWC,https://cewacor.nic.in
GEM/2024/B/8232013,Supply of Ground Turmeric Powder,GeM Ration Category,Spices & Condiments,Supply of pure Turmeric Powder,Ground Turmeric Powder,"Curcumin min 3.0%, moisture max 10.0%, total ash max 9.0%, acid insoluble max 1.5%",IS 2446,IS 2446: Turmeric Whole and Ground,Current,GeM,https://gem.gov.in
2025_KARNATAKA_912014_1,Supply of Stemless Chilli Powder,KFCSC Distribution Wing,Spices & Condiments,Procurement of ground Chilli Powder,Ground Red Chilli Powder,"Ether extract min 12.0%, moisture max 10.0%, total ash max 8.0%, crude fiber max 28.0%",IS 2445,IS 2445: Chilli Whole and Ground,Current,Karnataka e-Proc,https://karnataka.gov.in
2026_FOOD_912015_1,Supply of High Energy Fortified Biscuits,FSSAI Quality Assurance,Processed Food & Bakery,Supply of Fortified Protein Biscuits,High Energy Fortified Biscuits,"Protein min 10.0%, fat min 12.0%, energy min 450 kcal/100g, moisture max 4.5%",IS 1011,IS 1011: Biscuits - Specification,Current,FSSAI Portal,https://fssai.gov.in
2024_INDIAN_912016_1,Procurement of Packaged Drinking Water,IRCTC Catering,Beverages & Packaged Water,Rate contract for Drinking Water containers,Packaged Drinking Water,"TDS 50-250 mg/L, pH 6.5-8.5, turbidity < 1 NTU, microbiological parameters ABSENT",IS 14543,IS 14543: Packaged Drinking Water Specification,Current,IRCTC,https://irctc.com
2025_ANDHRA_912017_1,Supply of GC-MS/MS System,APSCSC Storage Wing,Food Quality Testing,"Procurement of Triple Quadrupole GC-MS/MS System",GC-MS/MS Testing System,"Mass range 10-1050 m/z, MRM speed > 800 transitions/sec, EI source, auto-sampler",Not Specified,FSSAI Manual of Methods / ISO 17025 Compliance,Current,APSCSC,http://apscsc.gov.in
2026_MAHARASHTRA_912018_1,Supply of ICP-MS Analyzer,MSAMB Procurement,Food Quality Testing,Installation of High-Sensitivity ICP-MS system,ICP-MS Spectrometer,"Quadrupole mass analyzer, octopole reaction cell, detection limit < 1 ppt for heavy metals",Not Specified,FSSAI Contaminants Regulations / IS 3025 Heavy Metal,Current,CPPP,https://eprocure.gov.in
2024_KERALA_912019_1,Procurement of Rapid Aflatoxin Analyzer,Supplyco Procurement,Food Quality Testing,Procurement of Fluorometric Mycotoxin System,Rapid Aflatoxin Analyzer,"Quantitative testing for Aflatoxin B1 B2 G1 G2, testing time < 15 mins",IS 16228,IS 16228 / FSSAI Method for Determination of Aflatoxins,Current,Supplyco,https://supplycokerala.com"""

    f1 = io.StringIO(file_1_payload.strip())
    reader = csv.DictReader(f1)
    for row in reader:
        product = row['Product'].strip()
        desc = row['Tender_Description'].strip()
        reqs = row['Technical_Requirement'].strip()
        std = row['Applicable_IS_Standard'].strip()
        dept = row['Department'].strip()
        
        base_asst_a = f"For the product '{product}' issued by '{dept}', the procurement requires compliance with {std}. Core technical parameters state: {reqs}. Framework description context: {desc}."
        raw_records.append((product, base_asst_a, "FOOD"))
    return raw_records

def parse_medical_payload(raw_records):
    """Parses raw text stream arrays matching the newly issued Medical Category columns."""
    file_2_payload = """Tender_ID,Tender_Title,Department,Sector,Tender_Description,Product,Technical_Requirement,IS_Standard_Mentioned,Applicable_IS_Standard,Standard_Status,Source,Source_URL
2026_TAMIL_851001_1,Supply of Heart Lung Machine,TNMSC Procurement Division,Medical Equipment,5-pump Cardio Pulmonary Bypass console,Heart Lung Machine (CPB System),"5 independent pump heads, pulsatile module, bubble detect, battery backup > 120 mins",IS 13450 (Part 1),IS 13450 (Part 1): Medical Electrical Equipment Safety,Current,TNMSC Portal,http://tn.gov.in
GEM/2024/B/7121002,Supply of High-End Patient Monitor,GeM Hospital Supplies Category,Medical Equipment,Modular Multiparameter Patient Monitors,High-End Patient Monitor (Multipara),"15-inch color touchscreen, ECG, SpO2, NIBP, 2x IBP, EtCO2, arrhythmia analysis",IS 13450 (Part 2/Sec 27),IS 13450 (Part 2/Sec 27): Requirements for Safety of ECG Monitoring,Current,GeM,https://gem.gov.in
2025_AIIMS_851003_1,Procurement of Anesthesia Workstation,AIIMS New Delhi Cardiology,Medical Equipment,Advanced Anesthesia delivery workstation,Anesthesia Workstation,"Integrated ventilator, dual selectatec mounts, fresh gas compensation, oxygen monitoring",IS 13450 (Part 2/Sec 13),IS 13450 (Part 2/Sec 13): Safety for Anesthetic Workstations,Current,CPPP,https://eprocure.gov.in
2026_AIIMS_851004_1,Supply of Surgical Diathermy Unit,AIIMS Bhopal Anesthesiology,Medical Equipment,High Frequency Electrosurgical Generator,Surgical Diathermy (ESU),"Microprocessor controlled, output min 300W cut / 120W coag, monopolar and bipolar",IS 13450 (Part 2/Sec 2),IS 13450 (Part 2/Sec 2): Requirements for High Frequency Surgical Equipment,Current,CPPP,https://eprocure.gov.in
2024_JIPMER_851005_1,Supply of Defibrillator Monitor,JIPMER Puducherry Nephrology,Medical Equipment,Biphasic Defibrillator Monitors with External Pacemaker,Defibrillator Monitor,"Biphasic tech, up to 360J, synchronous cardioversion, 7-inch display, manual & AED",IS 13450 (Part 2/Sec 4),IS 13450 (Part 2/Sec 4): Requirements for Safety of Cardiac Defibrillators,Current,CPPP,https://eprocure.gov.in
2025_INDIAN_851006_1,Supply of Infusion Pump Volumetric,IPC Control Division,Medical Equipment,Volumetric Infusion Pumps rate contract,Infusion Pump (Volumetric),"Flow rate 0.1 to 1200 ml/h, occlusion alarm (3 steps), free flow protection",IS 13450 (Part 2/Sec 24),IS 13450 (Part 2/Sec 24): Safety of Infusion Pumps and Controllers,Current,IPC Portal,https://ipc.gov.in
2026_DEF_101007_1,Procurement of Syringe Infusion Pump,AFMSD Armed Forces,Medical Equipment,Micro Syringe Drivers for Neonatal ICU,Syringe Infusion Pump,"Compatible with standard syringes 5ml to 60ml, size detection, flow 0.01 to 1500 ml/h",IS 13450 (Part 2/Sec 24),IS 13450 (Part 2/Sec 24): Safety of Infusion Pumps and Controllers,Current,Defense Portal,https://defproc.gov.in
2024_KERALA_851008_1,Procurement of ICU Electric Ventilator,KMSCL Equipment Wing,Medical Equipment,High-End Mechanical Ventilators,ICU Electric Ventilator,"Turbine based, 12-inch touchscreen, VCV, PCV, SIMV, PSV, HFNC, capnography",IS 13450 (Part 2/Sec 12),IS 13450 (Part 2/Sec 12): Safety of Critical Care Ventilators,Current,KMSCL Portal,https://kerala.gov.in
2025_BIHAR_851009_1,Supply of Electric ICU Bed,BMSICL Infrastructure Wing,Hospital Furniture,Motorized ICU Beds with CPR release,Electric ICU Bed (5-Function),"4 split side rails, nurse control panel, height adjustment, central braking",IS 7454,IS 7454: Specification for Adjustable Hospital Beds,Current,BMSICL,https://bmsicl.gov.in
2026_SAFDARJUNG_851010_1,Supply of Hydraulic Operating Table,Safdarjung Critical Care,Hospital Furniture,Universal Hydraulic Surgical Tables,Hydraulic Operating Table,"Stainless steel 304, radiolucent top for C-arm, capacity > 250 kg, tilting",IS 5602,IS 5602: Specification for Hydraulic Operating Tables,Current,CPPP,https://eprocure.gov.in
2024_AIIMS_851011_1,Procurement of Shadowless Surgical LED OT Light,AIIMS Raipur Central Store,Hospital Furniture,Ceiling Mounted Dual Dome OT LED Lights,Surgical OT LED Light,"Dual dome intensity > 160k + 120k Lux, CRI > 95, integrated wireless HD camera",IS 13450 (Part 2/Sec 41),IS 13450 (Part 2/Sec 41): Requirements for Surgical Luminaires,Current,CPPP,https://eprocure.gov.in
2025_PGIMER_851012_1,Supply of Steam Sterilizer Autoclave,PGIMER Chandigarh Radiodiagnosis,Hospital Furniture,Double Door High Pressure Autoclave for CSSD,Steam Sterilizer Autoclave,"SS 316L chamber, processor controlled, sliding doors, vacuum pump system",IS 3829 (Part 1),IS 3829 (Part 1): Specification for Rectangular Steam Sterilizers,Current,PGIMER,https://pgimer.edu.in
2026_CDSCO_851013_1,Procurement of Ward Wheelchair,CDSCO HQ New Delhi,Hospital Furniture,Chrome Plated Folding Wheelchairs,Hospital Ward Wheelchair,"Heavy-duty steel frame, foldable, fixed armrest, solid rubber tires, load 120 kg",IS 7459,IS 7459: Specification for Folding Wheelchairs,Current,CDSCO Portal,https://cdsco.gov.in
2024_CENTRAL_851014_1,Supply of Sterile Hypodermic Syringes,CDTL Mumbai Analytical Division,Consumables,Annual Rate Contract for disposable syringes,Sterile Hypodermic Syringes,"Polypropylene barrel, non-toxic, non-pyrogenic, Luer lock tip, EO sterilized",IS 10258,IS 10258: Sterile Hypodermic Syringes for Single Use,Current,CDSCO Portal,https://cdsco.gov.in
2025_GOVERNMENT_851015_1,Bulk Supply of Hypodermic Needles,GMCH Chandigarh Orthopedics,Consumables,Disposable hypodermic needles of standard gauges,Sterile Hypodermic Needles,"Stainless steel tubing, siliconized surface, color coded hub, ultra-sharp",IS 10654,IS 10654: Sterile Hypodermic Needles for Single Use,Current,CPPP,https://eprocure.gov.in
2026_TAMIL_851016_1,Supply of Surgical Rubber Gloves,TNMSC Procurement Division,Consumables,Natural Rubber Latex Surgical Gloves rate contract,Surgical Rubber Gloves,"Anatomically shaped, textured surface, tensile strength > 24 MPa, AQL 1.5",IS 4148,IS 4148: Surgical Rubber Gloves Specification,Current,TNMSC Portal,http://tn.gov.in
GEM/2024/B/7121017,Supply of Absorbable Surgical Sutures,GeM Hospital Supplies Category,Consumables,Synthetic Absorbable Braided Coated Sutures,Absorbable Surgical Sutures,"Copolymer of 90% glycolide and 10% L-lactide, coated with calcium stearate",IS 4987,IS 4987: Specification for Absorbable Surgical Sutures,Current,GeM,https://gem.gov.in
2025_AIIMS_851018_1,Supply of Disposable Blood Bag Systems,AIIMS New Delhi Cardiology,Consumables,Disposable Plastic Blood Bags with Anticoagulant,Disposable Blood Bag Systems,"Medical grade PVC film, flexible, non-stick, 16G ultra-thin donor needle",IS 15152,IS 15152: Plastics Containers for Blood Formulations,Current,CPPP,https://eprocure.gov.in
2026_AIIMS_851019_1,Procurement of Advanced HPLC System,AIIMS Bhopal Anesthesiology,Laboratory,Quaternary Gradient HPLC System for drug analysis,HPLC Testing System,"Quaternary pump 600 bar, autosampler, column oven up to 80C, 21 CFR Part 11",Not Specified,IPC Guidelines / IS 9000 Quality Management / ISO 17025,Current,CPPP,https://eprocure.gov.in
2024_JIPMER_851020_1,Supply of UV-Visible Spectrophotometer,JIPMER Puducherry Nephrology,Laboratory,Microprocessor Double Beam UV-Vis Spectrophotometer,UV-Vis Spectrophotometer,"Wavelength 190nm to 1100nm, bandwidth 1.0 nm, deuterium & tungsten lamps",Not Specified,Indian Pharmacopoeia (IP) General Chapter - Spectrophotometry,Current,CPPP,https://eprocure.gov.in
2025_INDIAN_851021_1,Procurement of Clinical Chemistry Analyzer,IPC Quality Control Division,Laboratory,Floor Standing Automated Biochemistry Analyzer,Clinical Chemistry Analyzer,"Grating spectrophotometry, reagent carousel, clot detection, HIS interface",IS 13450 (Part 1),IS 13450 (Part 1): Laboratory & Medical Equipment Safety,Current,IPC Portal,https://ipc.gov.in
2026_DEF_101022_1,Supply of Biological Safety Cabinet,AFMSD Armed Forces,Laboratory,Class II Type A2 Biosafety Cabinets,Biological Safety Cabinet,"70% recirculation, 30% exhaust via HEPA, SS 304 interior, UV lamp",IS 14203,IS 14203: Laminar Flow Clean Air Cabinets Testing,Current,Defense Portal,https://defproc.gov.in"""

    f2 = io.StringIO(file_2_payload.strip())
    reader = csv.DictReader(f2)
    for row in reader:
        product = row['Product'].strip()
        desc = row['Tender_Description'].strip()
        reqs = row['Technical_Requirement'].strip()
        std = row['Applicable_IS_Standard'].strip()
        dept = row['Department'].strip()
        
        base_asst_a = f"For medical infrastructure item '{product}' managed by '{dept}', manufacturing protocols require compliance via standard tracking parameter {std}. Operational checks mandate: {reqs}. Description metadata parameters: {desc}."
        raw_records.append((product, base_asst_a, "MEDICAL"))
    return raw_records

def load_historical_datasets(raw_records):
    """Safely extracts historical background files to append into the record log."""
    # 1. BIS Civil Building Materials (Excel)
    civil_excel = os.path.join("Datasets", "BIS_Civil_Building_Materials_Standards.xlsx")
    if os.path.exists(civil_excel):
        try:
            df = pd.read_excel(civil_excel, sheet_name='Sheet1')
            for _, row in df.iterrows():
                std_id = clean_str(row.get('Standard_ID'))
                title = clean_str(row.get('Title'))
                scope = clean_str(row.get('Scope'))
                sector = clean_str(row.get('Sector'))
                dept = clean_str(row.get('Department'))
                if std_id:
                    user_item = f"Standard {std_id} ({title})"
                    base_asst_a = f"Standard {std_id} reference code blueprint maps explicitly to the '{title}' tracking domain under the engineering scope segment of '{sector}' (Regulatory Unit: {dept}). Document framework summary parameters: {scope}"
                    raw_records.append((user_item, base_asst_a, "CIVIL"))
        except Exception as e:
            print(f"Skipping civil_excel tracking item: {e}")

    # 2. BIS Electrical Standards (CSV)
    elec_csv = os.path.join("Datasets", "BIS_Electrical_Standards - Sheet1 (1).csv")
    if os.path.exists(elec_csv):
        try:
            df = pd.read_csv(elec_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                std_id = clean_str(row.get('Standard_ID'))
                title = clean_str(row.get('Title'))
                scope = clean_str(row.get('Scope'))
                sector = clean_str(row.get('Sector'))
                dept = clean_str(row.get('Department'))
                if std_id:
                    user_item = f"Standard {std_id} ({title})"
                    base_asst_a = f"Electrical deployment architecture tracking reference standard {std_id} covers structural criteria matching '{title}' operating safely within sector parameter layout '{sector}' (Division: {dept}). Operational technical scope states: {scope}"
                    raw_records.append((user_item, base_asst_a, "CIVIL"))
        except Exception as e:
            print(f"Skipping elec_csv parsing thread lines: {e}")

    # 3. BIS Medical Equipment Standards (CSV)
    med_csv = os.path.join("Datasets", "BIS_Medical_Equipment. - Sheet1.csv")
    if os.path.exists(med_csv):
        try:
            df = pd.read_csv(med_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                std_id = clean_str(row.get('Standard_ID'))
                title = clean_str(row.get('Title'))
                scope = clean_str(row.get('Scope'))
                sector = clean_str(row.get('Sector'))
                dept = clean_str(row.get('Department'))
                if std_id:
                    user_item = f"Standard {std_id} ({title})"
                    base_asst_a = f"Biomedical clinical equipment guidelines under tracking standard index {std_id} establishes structural criteria matching '{title}' verified within diagnostic sector division '{sector}' (Authority: {dept}). Technical testing parameters overview: {scope}"
                    raw_records.append((user_item, base_asst_a, "MEDICAL"))
        except Exception as e:
            print(f"Skipping historical med_csv configuration loop: {e}")

    # 4. Old food_data.csv compilation pipeline
    old_food_csv = os.path.join("Datasets", "food_data.csv")
    if os.path.exists(old_food_csv):
        try:
            df = pd.read_csv(old_food_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                prod = clean_str(row.get('Product / Concept (User Query)'))
                title = clean_str(row.get('Standard Title'))
                is_code = clean_str(row.get('Primary IS Code & Version'))
                cross_ref = clean_str(row.get('Allied / Cross-Referenced Standards (Test Methods Packaging Safety)'))
                cert = clean_str(row.get('Mandatory Certification / Statutory Rules'))
                if prod:
                    base_asst_a = f"Consumable product mapping files for '{prod}' verify that the primary Indian Standard code parameters are anchored to {is_code} ({title}). Allied material test specifications and storage rules require compliance with {cross_ref}, bound to mandatory certification codes: {cert}."
                    raw_records.append((prod, base_asst_a, "FOOD"))
        except Exception as e:
            print(f"Skipping old food_csv parsing iteration: {e}")

    # 5. ID26108 Procurement Standards training records
    id_csv = os.path.join("Datasets", "ID26108_Procurement_Standards_Training_Dataset (3).csv")
    if os.path.exists(id_csv):
        try:
            df = pd.read_csv(id_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                raw_spec = clean_str(row.get('Raw_Procurement_Specification'))
                std_id = clean_str(row.get('Primary_Standard_ID'))
                title = clean_str(row.get('Official_Standard_Title'))
                st_type = clean_str(row.get('Standard_Type'))
                if raw_spec:
                    base_asst_a = f"Regarding procurement metric requirements targeting '{raw_spec}', the engineering blueprint aligns parameter vectors to official index code {std_id} ({title}), categorized directly under standard structural type classification '{st_type}'."
                    raw_records.append((raw_spec, base_asst_a, "GENERAL"))
        except Exception as e:
            print(f"Skipping historical id_csv profile line parsing: {e}")

    # 6. civil_procurement_training_dataset-3.xlsx Multi-sheet parser
    civil_train_xlsx = os.path.join("Datasets", "civil_procurement_training_dataset-3.xlsx")
    if os.path.exists(civil_train_xlsx):
        try:
            xls = pd.ExcelFile(civil_train_xlsx)
            for sheet in xls.sheet_names:
                df_sheet = pd.read_excel(civil_train_xlsx, sheet_name=sheet)
                for _, row in df_sheet.iterrows():
                    row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                    first_val = str(row.values[0]) if len(row) > 0 else "Record"
                    base_asst_a = f"For infrastructure deployment under context sheet '{sheet}', specific raw procurement parameters state: {row_str}"
                    raw_records.append((f"{sheet} specification {first_val}", base_asst_a, "CIVIL"))
        except Exception as e:
            print(f"Skipping multisheet civil_procurement excel read: {e}")

    return raw_records

if __name__ == "__main__":
    records_pool = []

    print("Step 1: Extracting raw text streams from updated fields...")
    records_pool = parse_food_payload(records_pool)
    records_pool = parse_medical_payload(records_pool)

    print("Step 2: Processing available local background dataset directories...")
    records_pool = load_historical_datasets(records_pool)

    # Compile and shuffle partitions securely
    seen_queries = set()
    jsonl_output = []

    print("Step 3: Activating domain-isolated humanizing wrappers...")
    for user_item, base_asst_a, domain_type in records_pool:
        if not user_item or not base_asst_a:
            continue
            
        unique_key = f"{domain_type}||{user_item.lower().strip()}"
        if unique_key not in seen_queries:
            seen_queries.add(unique_key)
            
            # Map structural tokens using contextual variation shuffler
            chatml_record = generate_messages(user_item, base_asst_a, domain_type)
            jsonl_output.append(json.dumps(chatml_record))

    # Scramble elements completely to clear sorting order memorization bugs
    random.shuffle(jsonl_output)

    output_file = "master_procurement_training_humanized.jsonl"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(jsonl_output))

    print(f"\n🎉 [Success] Hardened dataset successfully generated!")
    print(f"Compiled total dataset records pool size: {len(jsonl_output)} rows -> Written to '{output_file}'")
