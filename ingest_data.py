import os
import io
import csv
import pandas as pd
import chromadb
from chromadb.utils import embedding_functions

# Initialize Local ChromaDB storage registry
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Forces the vectorized processing straight onto your M4 Mac's GPU cores (mps)
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2",
    device="mps" 
)

# Create a clean data collection partition
collection = chroma_client.get_or_create_collection(
    name="procurement_standards", 
    embedding_function=embedding_func
)

def get_path(filename):
    return os.path.join("Datasets", filename)

def clean_str(val):
    return str(val).strip() if pd.notna(val) else ""

def add_to_vector_db(doc_id, text, metadata):
    """Inserts a structured document string securely into the vector database index."""
    collection.add(
        documents=[text],
        metadatas=[metadata],
        ids=[doc_id]
    )

if __name__ == "__main__":
    print("🚀 Initializing Multi-File Procurement Vector Store Engine...")
    global_counter = 0

    # -----------------------------------------------------------------
    # FILE 1: Tender Dataset - Food Grains & Spices (Inlined)
    # -----------------------------------------------------------------
    file_1_payload = """Tender_ID,Tender_Title,Department,Sector,Tender_Description,Product,Technical_Requirement,IS_Standard_Mentioned,Applicable_IS_Standard,Standard_Status,Source,Source_URL
2024_INDIAN_912016_1,Procurement of Packaged Drinking Water,IRCTC Catering,Beverages & Packaged Water,Rate contract for Drinking Water containers,Packaged Drinking Water,"TDS 50-250 mg/L, pH 6.5-8.5, turbidity < 1 NTU, microbiological parameters ABSENT",IS 14543,IS 14543: Packaged Drinking Water Specification,Current,IRCTC,irctc.com
2025_ANDHRA_912017_1,Supply of GC-MS/MS System,APSCSC Storage Wing,Food Quality Testing,"Procurement of Triple Quadrupole GC-MS/MS System",GC-MS/MS Testing System,"Mass range 10-1050 m/z, MRM speed > 800 transitions/sec, EI source, auto-sampler",Not Specified,FSSAI Manual of Methods / ISO 17025 Compliance,Current,APSCSC,apscsc.gov.in
2026_MAHARASHTRA_912018_1,Supply of ICP-MS Analyzer,MSAMB Procurement,Food Quality Testing,Installation of High-Sensitivity ICP-MS system,ICP-MS Spectrometer,"Quadrupole mass analyzer, octopole reaction cell, detection limit < 1 ppt for heavy metals",Not Specified,FSSAI Contaminants Regulations / IS 3025 Heavy Metal,Current,CPPP,eprocure.gov.in
2024_KERALA_912019_1,Procurement of Rapid Aflatoxin Analyzer,Supplyco Procurement,Food Quality Testing,Procurement of Fluorometric Mycotoxin System,Rapid Aflatoxin Analyzer,"Quantitative testing for Aflatoxin B1 B2 G1 G2, testing time < 15 mins",IS 16228,IS 16228 / FSSAI Method for Determination of Aflatoxins,Current,Supplyco,supplycokerala.com"""

    f1 = io.StringIO(file_1_payload.strip())
    reader = csv.DictReader(f1)
    for row in reader:
        global_counter += 1
        text = f"Product: {row['Product']}. Department: {row['Department']}. Standard: {row['Applicable_IS_Standard']}. Technical Requirements: {row['Technical_Requirement']}. Description: {row['Tender_Description']}."
        add_to_vector_db(f"food_tender_{global_counter}", text, {"domain": "FOOD", "source": "Inlined_Food"})
   
    # -----------------------------------------------------------------
    # FILE 2: Tender Dataset - Medical Devices & Furniture (Inlined)
    # -----------------------------------------------------------------
    file_2_payload = """Tender_ID,Tender_Title,Department,Sector,Tender_Description,Product,Technical_Requirement,IS_Standard_Mentioned,Applicable_IS_Standard,Standard_Status,Source,Source_URL
2026_TAMIL_851001_1,Supply of Heart Lung Machine,TNMSC Procurement Division,Medical Equipment,5-pump Cardio Pulmonary Bypass console,Heart Lung Machine (CPB System),"5 independent pump heads, pulsatile module, bubble detect, battery backup > 120 mins",IS 13450 (Part 1),IS 13450 (Part 1): Medical Electrical Equipment Safety,Current,TNMSC Portal,tn.gov.in
GEM/2024/B/7121002,Supply of High-End Patient Monitor,GeM Hospital Supplies Category,Medical Equipment,Modular Multiparameter Patient Monitors,High-End Patient Monitor (Multipara),"15-inch color touchscreen, ECG, SpO2, NIBP, 2x IBP, EtCO2, arrhythmia analysis",IS 13450 (Part 2/Sec 27),IS 13450 (Part 2/Sec 27): Requirements for Safety of Electrocardiographic Monitoring Equipment,Current,GeM,gem.gov.in
2025_AIIMS_851003_1,Procurement of Anesthesia Workstation,AIIMS New Delhi Cardiology,Medical Equipment,Advanced Anesthesia delivery workstation,Anesthesia Workstation,"Integrated ventilator, dual selectatec vaporizer mounts, fresh gas compensation, oxygen monitoring",IS 13450 (Part 2/Sec 13),IS 13450 (Part 2/Sec 13): Safety for Anesthetic Workstations,Current,CPPP,eprocure.gov.in
2026_AIIMS_851004_1,Supply of Surgical Diathermy Unit,AIIMS Bhopal Anesthesiology,Medical Equipment,High Frequency Electrosurgical Generator,Surgical Diathermy (ESU),"Microprocessor controlled, power output min 300W cut / 120W coag, monopolar and bipolar",IS 13450 (Part 2/Sec 2),IS 13450 (Part 2/Sec 2): Requirements for High Frequency Surgical Equipment,Current,CPPP,eprocure.gov.in
2024_JIPMER_851005_1,Supply of Defibrillator Monitor,JIPMER Puducherry Nephrology,Medical Equipment,Biphasic Defibrillator Monitors with External Pacemaker,Defibrillator Monitor,"Biphasic tech, energy selection up to 360J, synchronous cardioversion, 7-inch display, manual & AED",IS 13450 (Part 2/Sec 4),IS 13450 (Part 2/Sec 4): Requirements for Safety of Cardiac Defibrillators,Current,CPPP,eprocure.gov.in
2025_INDIAN_851006_1,Supply of Infusion Pump Volumetric,IPC Control Division,Medical Equipment,Volumetric Infusion Pumps rate contract,Infusion Pump (Volumetric),"Flow rate 0.1 to 1200 ml/h, occlusion alarm (3 steps), free flow protection",IS 13450 (Part 2/Sec 24),IS 13450 (Part 2/Sec 24): Safety of Infusion Pumps and Controllers,Current,IPC Portal,ipc.gov.in
2026_DEF_101007_1,Procurement of Syringe Infusion Pump,AFMSD Armed Forces,Medical Equipment,Micro Syringe Drivers for Neonatal ICU,Syringe Infusion Pump,"Compatible with standard syringes 5ml to 60ml, size detection, flow 0.01 to 1500 ml/h",IS 13450 (Part 2/Sec 24),IS 13450 (Part 2/Sec 24): Safety of Infusion Pumps and Controllers,Current,Defense Portal,defproc.gov.in
2024_KERALA_851008_1,Procurement of ICU Electric Ventilator,KMSCL Equipment Wing,Medical Equipment,High-End Mechanical Ventilators,ICU Electric Ventilator,"Turbine based, 12-inch touchscreen, VCV, PCV, SIMV, PSV, HFNC, capnography",IS 13450 (Part 2/Sec 12),IS 13450 (Part 2/Sec 12): Safety of Critical Care Ventilators,Current,KMSCL Portal,kerala.gov.in
2025_BIHAR_851009_1,Supply of Electric ICU Bed,BMSICL Infrastructure Wing,Hospital Furniture,Motorized ICU Beds with CPR release,Electric ICU Bed (5-Function),"4 split side rails, nurse control panel, height adjustment, central braking",IS 7454,IS 7454: Specification for Adjustable Hospital Beds,Current,BMSICL,bmsicl.gov.in
2026_SAFDARJUNG_851010_1,Supply of Hydraulic Operating Table,Safdarjung Critical Care,Hospital Furniture,Universal Hydraulic Surgical Tables,Hydraulic Operating Table,"Stainless steel 304, radiolucent top for C-arm, capacity > 250 kg, tilting",IS 5602,IS 5602: Specification for Hydraulic Operating Tables,Current,CPPP,eprocure.gov.in
2024_AIIMS_851011_1,Procurement of Shadowless Surgical LED OT Light,AIIMS Raipur Central Store,Hospital Furniture,Ceiling Mounted Dual Dome OT LED Lights,Surgical OT LED Light,"Dual dome intensity > 160k + 120k Lux, CRI > 95, integrated wireless HD camera",IS 13450 (Part 2/Sec 41),IS 13450 (Part 2/Sec 41): Requirements for Surgical Luminaires,Current,CPPP,eprocure.gov.in
2025_PGIMER_851012_1,Supply of Steam Sterilizer Autoclave,PGIMER Chandigarh Radiodiagnosis,Hospital Furniture,Double Door High Pressure Autoclave for CSSD,Steam Sterilizer Autoclave,"SS 316L chamber, processor controlled, sliding doors, vacuum pump system",IS 3829 (Part 1),IS 3829 (Part 1): Specification for Rectangular Steam Sterilizers,Current,PGIMER,pgimer.edu.in
2026_CDSCO_851013_1,Procurement of Ward Wheelchair,CDSCO HQ New Delhi,Hospital Furniture,Chrome Plated Folding Wheelchairs,Hospital Ward Wheelchair,"Heavy-duty steel frame, foldable, fixed armrest, solid rubber tires, load 120 kg",IS 7459,IS 7459: Specification for Folding Wheelchairs,Current,CDSCO Portal,cdsco.gov.in
2024_CENTRAL_851014_1,Supply of Sterile Hypodermic Syringes,CDTL Mumbai Analytical Division,Consumables,Annual Rate Contract for disposable syringes,Sterile Hypodermic Syringes,"Polypropylene barrel, non-toxic, non-pyrogenic, Luer lock tip, EO sterilized",IS 10258,IS 10258: Sterile Hypodermic Syringes for Single Use,Current,CDSCO Portal,cdsco.gov.in
2025_GOVERNMENT_851015_1,Bulk Supply of Hypodermic Needles,GMCH Chandigarh Orthopedics,Consumables,Disposable hypodermic needles of standard gauges,Sterile Hypodermic Needles,"Stainless steel tubing, siliconized surface, color coded hub, ultra-sharp",IS 10654,IS 10654: Sterile Hypodermic Needles for Single Use,Current,CPPP,eprocure.gov.in
2026_TAMIL_851016_1,Supply of Surgical Rubber Gloves,TNMSC Procurement Division,Consumables,Natural Rubber Latex Surgical Gloves rate contract,Surgical Rubber Gloves,"Anatomically shaped, textured surface, tensile strength > 24 MPa, AQL 1.5",IS 4148,IS 4148: Surgical Rubber Gloves Specification,Current,TNMSC Portal,tn.gov.in
GEM/2024/B/7121017,Supply of Absorbable Surgical Sutures,GeM Hospital Supplies Category,Consumables,Synthetic Absorbable Braided Coated Sutures,Absorbable Surgical Sutures,"Copolymer of 90% glycolide and 10% L-lactide, coated with calcium stearate",IS 4987,IS 4987: Specification for Absorbable Surgical Sutures,Current,GeM,gem.gov.in"""

    f2 = io.StringIO(file_2_payload.strip())
    reader = csv.DictReader(f2)
    for row in reader:
        global_counter += 1
        text = f"Medical Product: {row['Product']}. Department: {row['Department']}. Sector: {row['Sector']}. Standard Specification: {row['Applicable_IS_Standard']}. Technical Metrics: {row['Technical_Requirement']}. Description: {row['Tender_Description']}."
        add_to_vector_db(f"medical_tender_{global_counter}", text, {"domain": "MEDICAL", "source": "Inlined_Medical"})

    # -----------------------------------------------------------------
    # EXTERNAL LOCAL DATASET FOLDER PARSING PATHS
    # -----------------------------------------------------------------
    # 3. BIS Civil Building Materials (Excel)
    civil_excel = get_path('BIS_Civil_Building_Materials_Standards.xlsx')
    if os.path.exists(civil_excel):
        try:
            df = pd.read_excel(civil_excel, sheet_name='Sheet1')
            for _, row in df.iterrows():
                global_counter += 1
                std_id = clean_str(row.get('Standard_ID'))
                title = clean_str(row.get('Title'))
                scope = clean_str(row.get('Scope'))
                if std_id:
                    text = f"Civil Engineering Standard ID: {std_id}. Title: {title}. Scope & Regulations: {scope}. Sector: {clean_str(row.get('Sector'))}. Dept: {clean_str(row.get('Department'))}."
                    add_to_vector_db(f"civil_excel_{global_counter}", text, {"domain": "CIVIL", "source": "Local_Excel"})
        except Exception as e: print(f"Skipping civil_excel read: {e}")

    # 4. BIS Electrical Standards (CSV)
    elec_csv = get_path('BIS_Electrical_Standards - Sheet1 (1).csv')
    if os.path.exists(elec_csv):
        try:
            df = pd.read_csv(elec_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                global_counter += 1
                std_id = clean_str(row.get('Standard_ID'))
                if std_id:
                    text = f"Electrical Standard Code: {std_id}. Title: {clean_str(row.get('Title'))}. Technical Scope Limits: {clean_str(row.get('Scope'))}. Dept: {clean_str(row.get('Department'))}."
                    add_to_vector_db(f"elec_csv_{global_counter}", text, {"domain": "ELECTRICAL", "source": "Local_CSV"})
        except Exception as e: print(f"Skipping elec_csv read: {e}")

    # 5. Food Data (CSV)
    food_csv = get_path('food_data.csv')
    if os.path.exists(food_csv):
        try:
            df = pd.read_csv(food_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                global_counter += 1
                prod = clean_str(row.get('Product / Concept (User Query)'))
                if prod:
                    text = f"Consumable Product: {prod}. Standard Title: {clean_str(row.get('Standard Title'))}. Primary IS Code: {clean_str(row.get('Primary IS Code & Version'))}. Cross References: {clean_str(row.get('Allied / Cross-Referenced Standards (Test Methods Packaging Safety)'))}. Certifications: {clean_str(row.get('Mandatory Certification / Statutory Rules'))}."
                    add_to_vector_db(f"food_csv_{global_counter}", text, {"domain": "FOOD", "source": "Local_CSV"})
        except Exception as e: print(f"Skipping food_csv read: {e}")

    # 6. ID26108 Procurement Standards (CSV)
    id_csv = get_path('ID26108_Procurement_Standards_Training_Dataset (3).csv')
    if os.path.exists(id_csv):
        try:
            df = pd.read_csv(id_csv, on_bad_lines='skip')
            for _, row in df.iterrows():
                global_counter += 1
                raw_spec = clean_str(row.get('Raw_Procurement_Specification'))
                if raw_spec:
                    text = f"Requirement Specification: {raw_spec}. Applicable Standard: {clean_str(row.get('Primary_Standard_ID'))}. Title: {clean_str(row.get('Official_Standard_Title'))}. Classification Type: {clean_str(row.get('Standard_Type'))}."
                    add_to_vector_db(f"id_csv_{global_counter}", text, {"domain": "GENERAL", "source": "Local_CSV"})
        except Exception as e: print(f"Skipping id_csv read: {e}")

    # 7. Civil Procurement Training Dataset Workbook (Excel Multi-Sheet)
    civil_train_xlsx = get_path('civil_procurement_training_dataset-3.xlsx')
    if os.path.exists(civil_train_xlsx):
        try:
            xls = pd.ExcelFile(civil_train_xlsx)
            for sheet in xls.sheet_names:
                df_sheet = pd.read_excel(civil_train_xlsx, sheet_name=sheet)
                for _, row in df_sheet.iterrows():
                    global_counter += 1
                    row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                    text = f"Infrastructure Category Sheet [{sheet}]. Technical Parameters: {row_str}."
                    add_to_vector_db(f"civil_workbook_{global_counter}", text, {"domain": "CIVIL", "source": "Local_Excel_Workbook"})
        except Exception as e: print(f"Skipping civil workbook read: {e}")

    print(f"\n🎉 [Success] Local Vector Database built successfully! Indexed {global_counter} structural records into path folder: './chroma_db'")
