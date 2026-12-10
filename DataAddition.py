import io
import csv
import chromadb
from chromadb.utils import embedding_functions

# Initialize Local Persistent ChromaDB storage layer
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Force embedding computations onto Apple Silicon GPU cores (mps)
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2",
    device="mps"
)

# Fetch or create the unified procurement collection partition
collection = chroma_client.get_or_create_collection(
    name="procurement_standards", 
    embedding_function=embedding_func
)

def clean_row_data(row):
    """Maps varied spreadsheet row structures into a single standardized text format."""
    # Resolve conflicting Standard ID header tokens dynamically
    std_id = row.get("IS_Number", row.get("Standard_ID", row.get("Tender_ID", ""))).strip()
    title = row.get("Title", row.get("Standard_Title", row.get("Tender_Title", ""))).strip()
    scope = row.get("Scope", row.get("Tender_Description", "")).strip()
    reqs = row.get("Technical_Requirement", "").strip()
    dept = row.get("Department", row.get("BIS_Department", "")).strip()
    cert = row.get("Certification_Requirement", row.get("Certification", "")).strip()
    
    if not std_id or std_id.lower() == "nan":
        return None, None
        
    # Compile the scattered spreadsheet elements into a clean, searchable paragraph block
    structured_segments = [
        f"Standard Reference ID: {std_id}",
        f"Official Title Profile: {title}",
        f"Governing Department/Unit: {dept}" if dept else "",
        f"Factual Scope & Parameters: {scope}" if scope else "",
        f"Core Technical Metrics: {reqs}" if reqs else "",
        f"Mandatory Statutory Certification Rules: {cert}" if cert else ""
    ]
    compiled_text = ". ".join([s for s in structured_segments if s]) + "."
    return std_id, compiled_text

def stream_payload_to_chroma(raw_csv_string, domain_tag, source_label):
    """Parses a raw multi-line string stream directly into localized vector spaces."""
    f = io.StringIO(raw_csv_string.strip())
    reader = csv.DictReader(f)
    
    rows_appended = 0
    for row in reader:
        std_id, compiled_text = clean_row_data(row)
        if not std_id:
            continue
            
        # Construct unique, collision-proof ID strings for every single entry row
        doc_signature_id = f"file_patch_{source_label.lower()}_{std_id.replace(':', '_').replace(' ', '_').replace('/', '_')}"
        
        # Insert directly into the local vector tree catalog files
        collection.add(
            documents=[compiled_text],
            metadatas=[{"domain": domain_tag, "source": source_label}],
            ids=[doc_signature_id]
        )
        rows_appended += 1
        
    print(f"✅ [Ingested] Source: '{source_label}' | Added {rows_appended} high-density data rows to {domain_tag}.")
    return rows_appended

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 INITIATING AUTOMATED BULK INGESTION ENGINE FOR ALL 10 DATA SECTORS")
    print("=" * 70)

    # -----------------------------------------------------------------
    # FILE 1: Chemical & Inorganic Specifications
    # -----------------------------------------------------------------
    file_1_data = """IS_Number,Title,Year,Revision,Scope,Department,Chemical_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 247:2023,"SODIUM SULPHITE, ANHYDROUS SPECIFICATION",2023,Fifth Revision,"Prescribes chemical composition, purity limits, physical requirements, impurities tolerance, packaging, sampling methods, and conformity criteria for sodium sulphite, anhydrous specification.",Chemical,Inorganic Chemicals,Inorganic Chemicals Chemical / Compound,"inorganic chemicals, sodium sulphite","IS 1070, IS 264, IS 265, IS 266, IS 3025 (Part 2)",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 251:2024,"Soda Ash, Technical - Specification",2024,Fifth Revision,"Prescribes the chemical composition, purity limits, physical requirements, impurities tolerance, packaging, sampling methods, and conformity criteria for soda ash, technical - specification.",Chemical,Inorganic Chemicals,Soda Ash (Sodium Carbonate),"inorganic chemicals, soda ash (sodium carbonate)","IS 264, IS 3025 (Part 2), IS/IEC 60603 (Part 4), IS 18276, IS 18858",Current,Compulsory BIS Certification (DCPC QCO / Scheme-I),BIS Standards Database,https://bis.gov.in,Verified
IS 252:2013,Caustic soda - Specification,2013,Fourth Revision,"Prescribes the chemical composition, purity limits, physical requirements, impurities tolerance, packaging, sampling methods, and conformity criteria for caustic soda - specification.",Chemical,Acids & Alkalis,Caustic Soda (Sodium Hydroxide),"acids & alkalis, caustic soda (sodium hydroxide)","IS 1070, IS 1113, IS 1260 (Part 1), IS 2316, IS 264",Current,Compulsory BIS Certification (DCPC QCO / Scheme-I),BIS Standards Database,https://bis.gov.in,Verified
IS 266:2025,Sulphuric Acid - Specification,2025,Fifth Revision,"Prescribes the chemical composition, purity limits, physical requirements, impurities tolerance, packaging, sampling methods, and conformity criteria for sulphuric acid - specification.",Chemical,Acids & Alkalis,Sulphuric Acid,"acids & alkalis, sulphuric acid","IS 1260 (Part 1), IS 1388 (Part 1), IS 264, IS 3025 (Part 2), IS 3025 (Part 56)",Current,Compulsory BIS Certification (DCPC QCO / Scheme-I),BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_1_data, "CHEMICAL", "File_1_Chemicals")

    # -----------------------------------------------------------------
    # FILE 2: Cereals, Grains & Nutritional Fortification
    # -----------------------------------------------------------------
    file_2_data = """IS_Number,Title,Year,Revision,Scope,Department,Food_Agriculture_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 8220:1976,Specification for protein - Rich concentrated nutrient supplementary foods,1977,Original,"Prescribes the physical, chemical, microbiological, dimensional, and performance requirements, along with sampling methods and criteria for conformity.",Food & Agriculture,Cereals & Grains,Cereals & Grains Product / Material,"cereals & grains, protein, rich, concentrated","IS 2491, IS 7835, IS 7837, IS 1070, IS 2",Superseded,Compulsory BIS Certification (Scheme-I / FCO / QCO),BIS Standards Database,https://bis.gov.in,Verified
IS 10898:2023,FORTIFIED ATTA - SPECIFICATION(FIRST REVISION OF IS 10898),2023,First Revision,"Prescribes the physical, chemical, microbiological, dimensional, and performance requirements, along with sampling methods and criteria for conformity.",Food & Agriculture,Cereals & Grains,Cereals & Grains Product / Material,"cereals & grains, fortified, atta, 10898","IS 2491, IS 1070, IS 12100, IS 14818, IS 15151",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 17782:2021,FORTIFIED RICE KERNELS-SPECIFICATION,2021,Original,"Prescribes the physical, chemical, microbiological, dimensional, and performance requirements, along with sampling methods and criteria for conformity.",Food & Agriculture,Cereals & Grains,Rice Grain / Products,"cereals & grains, rice, grain, fortified, kernels","IS 2491, IS 1070, IS 4333 (Part 1), IS 4333 (Part 2), IS 4333 (Part 3)",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_2_data, "FOOD_AGRI", "File_2_Consumables")


    # -----------------------------------------------------------------
    # FILE 3: Water Resources, Quality & Hydrometry Engineering
    # -----------------------------------------------------------------
    file_3_data = """IS_Number,Title,Year,Revision,Scope,Department,WRD_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 201,Quality Tolerances for Water for Textile Industry,2022,Third Revision,"Specifies design criteria, construction requirements, performance specifications, safety measures, and field/laboratory testing protocols for quality tolerances for water for textile industry.",Water Resources / WRD,Water Quality,Water Quality Infrastructure,"water quality infrastructure, water quality, textile, tolerances","IS 1622, IS 3025 (Part 10), IS 3025 (Part 23), IS 3025 (Part 32), IS 3025 (Part 53)",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 1070,Reagent Grade Water Specification,2023,Fourth Revision,"Specifies design criteria, construction requirements, performance specifications, safety measures, and field/laboratory testing protocols for reagent grade water specification.",Water Resources / WRD,Water Quality,Water Quality Infrastructure,"water quality infrastructure, water quality, reagent, grade","IS 3025 (Part 14), IS 1622, IS 3025 (Part 15), IS 3025 (Part 35), IS 4905",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 3873,Laying .cement concrete/stone slab lining on canals - Code of practice,1993,Second Revision,"Specifies design criteria, construction requirements, performance specifications, safety measures, and field/laboratory testing protocols for laying .cement concrete/stone slab lining on canals.",Water Resources / WRD,Canals,Irrigation Canal & Water Conveyance Channel,"irrigation canal, canals, slab, concrete","IS 10430, IS 10466, IS 1128, IS 3622, IS 4558",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_3_data, "WATER_RESOURCES", "File_3_WRD")

    # -----------------------------------------------------------------
    # FILE 4: Civil Infrastructure Public Tender Matrix
    # -----------------------------------------------------------------
    file_4_data = """Tender_ID,Tender_Title,Organisation,Department,Tender_Type,Sector,Sub_Sector,Location,Publication_Date,Closing_Date,Product_or_Work,Tender_Description,Technical_Requirement,Material_or_Product,Specification_Keywords,IS_Standard_Mentioned,IS_Standard_Number,Standard_Title,Applicable_IS_Standard,Standard_Status,Referred_Standards,Test_Method_Standards,Certification_Requirement,Source,Source_URL,Tender_Document_URL,Verification_Status,Verification_Notes
2024_CPWD_798124_1,"Supply of 43 Grade Ordinary Portland Cement (OPC)",CPWD,CPWD,Open Tender,Civil / Construction / Infrastructure,Ordinary & Structural Works,"New Delhi",2024-03-07,2024-03-28,Ordinary Portland Cement 43 Grade,Procurement of 43 Grade Ordinary Portland Cement for structural concrete works.,"Ordinary Portland Cement 43 Grade conforming to IS 269:2015 with minimum 28 days compressive strength of 43 MPa, initial setting time not less than 30 minutes, final setting time not more than 600 minutes.",Ordinary Portland Cement 43 Grade,"ordinary, cement, grade, construction, portland",Yes,IS 269:2015,Ordinary Portland Cement 43 Grade - Specification,IS 269:2015,Current,"IS 383, IS 516",IS 516,Required,CPPP,https://eprocure.gov.in,https://eprocure.gov.in,Verified,Explicit standard cited in tender document
GEM/2024/B/4819205,Supply of Portland Pozzolana Cement (PPC) Fly Ash Based,NTPC Limited,NTPC Limited,GeM Custom Bid,Civil / Construction / Infrastructure,Portland & Structural Works,"Ramagundam",2024-05-29,2024-06-23,Portland Pozzolana Cement (PPC),Supply of 500 MT of Portland Pozzolana Cement (PPC) for ongoing civil construction.,"Portland Pozzolana Cement (fly ash based) conforming to IS 1489 (Part 1):2015, fineness by specific surface not less than 300 m2/kg, 28 days compressive strength not less than 33 MPa.",Portland Pozzolana Cement (PPC),"ppc, pozzolana, cement, construction, portland",Yes,IS 1489 (Part 1):2015,Portland Pozzolana Cement (PPC) - Specification,IS 1489 (Part 1):2015,Current,"IS 383, IS 516",IS 516,Not Mentioned,GeM,https://gem.gov.in,https://gem.gov.in,Verified,Explicit standard cited in tender document"""
    stream_payload_to_chroma(file_4_data, "CIVIL_INFRA", "File_4_Infrastructure")

    # -----------------------------------------------------------------
    # FILE 5: Transport Engineering & Automotive System Specs
    # -----------------------------------------------------------------
    file_5_data = """IS_Number,Title,Year,Revision,Scope,Department,Transport_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 624,Bicycle - Bicycle Rims - Specification,2025,Fourth Revision,"Specifies the constructional requirements, performance criteria, safety regulations, dimensional limits for bicycle rims.",Transport Engineering,Two-Wheelers,Bicycles & Light Two-Wheelers,"bicycles, two, wheelers, rims, bicycle","IS 1068, IS 2414, IS 513 (Part 1), IS 18215",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 1460,Automotive Diesel Fuel - Specification,2025,Seventh Revision,"Specifies the constructional requirements, performance criteria, safety regulations, dimensional limits for automotive diesel fuel.",Transport Engineering,Automotive Fuels,High Speed Diesel (HSD) Fuel,"high speed diesel, hsd, fuels, fuel, automotive",Not Available,Current,Mandatory Certification (ISI Mark / CMVR),BIS Standards Database,https://bis.gov.in,Verified
IS 2553 (Part 2),Safety glass - Specification: Part 2 for road transport,2019,First Revision,"Specifies the constructional requirements, performance criteria, safety regulations, dimensional limits for toughened & laminated safety glass.",Transport Engineering,Automotive Components,Toughened & Laminated Safety Glass,"toughened, laminated, safety glass, glass, transport, road",Not Available,Current,Mandatory Certification (ISI Mark / CMVR),BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_5_data, "TRANSPORT", "File_5_Automotive")

    # -----------------------------------------------------------------
    # FILE 6: Electronic & Information Technology Safety Controls
    # -----------------------------------------------------------------
    file_6_data = """IS_Number,Title,Year,Revision,Scope,Department,EIT_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS/CISPR 32,Electromagnetic Compatibility of Multimedia Equipment Emission Requirements,2019,Original,"Specifies the technical requirements, architecture, operational parameters, safety/security specifications, and testing methods for multimedia emissions.",Electronic & Information Technology,EMC & Electronic Safety,Multimedia Compression & Streaming Systems,"multimedia, emc, compatibility, electronic, emission, safety",Not Available,Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 616,"Audio, video and similar electronic apparatus - Safety requirements",2017,Fifth Revision,"Specifies the technical requirements, architecture, operational parameters, safety/security specifications, and verification methods for audio safety.",Electronic & Information Technology,Audio/Video & Multimedia,"Audio Amplifiers, Loudspeakers & Microphones","audio, video, loudspeakers, electronic, microphones, safety","IS 8504, IS 302 (Part 1), IS 13252 (Part 1)",Current,Mandatory BIS Registration (CRS / ISI Mark),BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_6_data, "ELECTRONICS", "File_6_EIT")

    # -----------------------------------------------------------------
    # FILE 7: Production General Metallurgy & Grinding Engineering
    # -----------------------------------------------------------------
    file_7_data = """IS_Number,Title,Year,Revision,Scope,Department,Engineering_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 21,Wrought Aluminium and Aluminium Alloys for Manufacture of Utensils - Specification,2025,Fifth Revision,"Specifies the manufacturing requirements, dimensions, material specifications, tolerances, mechanical properties, and inspection/testing procedures for wrought aluminium.",Production & General Engineering,Engineering Materials,"Aluminium Alloy Bars, Extrusions & Castings","aluminium alloy, extrusions, engineering, utensils, alloy, bars, castings","IS 10259, IS 2676, IS 2677, IS 504",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 210,Grey iron castings - Specification,2009,Fifth Revision,"Specifies the manufacturing requirements, dimensions, material specifications, tolerances, mechanical properties, and inspection/testing procedures for grey iron castings.",Production & General Engineering,Engineering Materials,Grey Iron & Spheroidal Graphite Iron Castings,"grey iron, foundry, castings, grey, materials","IS 13655, IS 1387, IS 1500, IS 4843, IS 5139",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS/ISO 603 (Part 1),Bonded abrasive products - Dimensions: Part 1 grinding wheels,2020,Original,"Specifies the manufacturing requirements, dimensions, material specifications, tolerances, mechanical properties, and testing procedures for bonded abrasive grinding wheels.",Production & General Engineering,Abrasives & Grinding,Bonded Abrasive Grinding Wheels,"bonded abrasive, grinding, wheels, external, cylindrical, dimensions","IS 15297, IS 551, IS 13068, IS 13942, IS 2",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_7_data, "PRODUCTION", "File_7_Engineering")

    # -----------------------------------------------------------------
    # FILE 8: Electrical Appliances & Transformer Infrastructure
    # -----------------------------------------------------------------
    file_8_data = """IS_Number,Title,Year,Revision,Scope,Electrical_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS 302 (Part 1),Household and Similar Electrical Appliances Safety Part 1 General Requirements,2024,Seventh Revision,"Specifies the design requirements, ratings, constructional details, dielectric properties, and type testing requirements for electrical appliances.",Electrical Appliances & Consumer Equipment,Electrical Appliances Equipment,"electrical appliances, consumer, household, safety, electrical","IS 10276, IS 10322, IS 11534, IS 1271",Current,Mandatory Certification (ISI Mark / CRS),BIS Standards Database,https://bis.gov.in,Verified
IS 1180 (Part 1),"Outdoor Type Oil Immersed Distribution Transformers Upto and Including 2 500 kVA",2014,Fourth Revision,"Specifies the design requirements, ratings, constructional details, dielectric properties, and performance criteria for distribution transformers.",Transformers & Reactors,Distribution Transformers,"distribution transformers, oil, reactors, kva","IS 16081, IS 11149, IS 12444, IS 13730",Current,Mandatory Certification (ISI Mark / CRS),BIS Standards Database,https://bis.gov.in,Verified
IS 7098 (Part 2),Cross-linked Polyethylene Insulated Cables for Working Voltages from 3.3 kV up to and including 33 kV,2011,Original,"Specifies the design requirements, ratings, constructional details, performance criteria, and testing requirements for heavy-duty armored power cables.",Power & Control Cables,XLPE Insulated Power Cables,"electrical, power, xlpe, cables, armoured","IS 8130, IS 5831, IS 3975",Current,Required,BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_8_data, "ELECTRICAL", "File_8_Power_Systems")

    # -----------------------------------------------------------------
    # FILE 9: Manufacturing Machining & Mechanical Hardware
    # -----------------------------------------------------------------
    file_9_data = """IS_Number,Title,Year,Revision,Scope,Mechanical_Category,Product,Keywords,Referred_Standards,Standard_Status,Certification_Requirement,BIS_Source,Source_URL,Verification_Status
IS/IEC 41,"Field acceptance tests to determine performance of hydraulic turbines",1996,Original,"Specifies the manufacturing requirements, dimensions, material specifications, and field acceptance testing procedures for turbomachinery.",Compressors & Turbomachinery,Pumps & Pumping Equipment,"pumps, compressors, acceptance, hydraulic, field, storage",Not Available,Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified
IS 655,Air ducts - Specification,2006,Second Revision,"Specifies the manufacturing requirements, dimensions, material specifications, tolerances, and inspection procedures for hvac air ducts.",Refrigeration & HVAC,Refrigeration & HVAC Component,"air ducts, hvac, air, refrigeration, component, ducts","IS 11149, IS 13262, IS 1363 (Part 1)",Current,Not Verified,BIS Standards Database,https://bis.gov.in,Verified"""
    stream_payload_to_chroma(file_9_data, "MECHANICAL", "File_9_Mechanical")

    # -----------------------------------------------------------------
    # FILE 10: Timber Stores & Wood Construction Blueprint Codes
    # -----------------------------------------------------------------
    file_10_data = """Standard_ID,Standard_Title,Product,Scope,Sector,BIS_Department,Technical_Committee,Standard_Type,Status,Original_Publication_Year,Latest_Revision_Year,Reaffirmation_Year,Amendments,Referred_Standards,Certification,Official_BIS_Source_URL,Verification_Status,Last_Verified_Date
IS 10 (Part 1):1990,Plywood Tea-Chests - Specification: Part 1 General (Fifth Revision),"Timber, Wood and Wood Products","Standardization requirements and technical provisions for plywood tea-chests covering physical and performance specifications.",Civil Engineering,Civil Engineering Department (CED),CED 09 - Timber And Timber Stores,Product Specification,Current,1991,1990,2025,None,"IS 10 (Part 3), IS 10 (Part 4), IS 1060",Not Available,https://bis.gov.in,VERIFIED,2026-09-09
IS 190:1991,Coniferous Sawn Timber (Baulks And Scantlings) - Specification (Fourth Revision),"Timber, Wood and Wood Products","Standardization requirements and technical provisions for coniferous sawn timber covering structural stores parameters.",Civil Engineering,Civil Engineering Department (CED),CED 09 - Timber And Timber Stores,Product Specification,Current,1991,1991,2025,None,"IS 1141:1993, IS 401:2001, IS 707:2011",Not Available,https://bis.gov.in,VERIFIED,2026-09-09"""
    stream_payload_to_chroma(file_10_data, "TIMBER_STORES", "File_10_CED")

    print("\n" + "=" * 70)
    print("🎉 ALL 10 COMPREHENSIVE DATA CHUNKS GRACEFULLY MERGED INTO VECTOR Store Engine!")
    print("=" * 70)
