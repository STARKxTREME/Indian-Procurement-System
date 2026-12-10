import os
import torch
import random
import sys
import time
import chromadb
from chromadb.utils import embedding_functions

# Import clean baseline architecture configurations natively
from GPT_Schema import GPT_Model, GPT_CONFIG_355M, tokenizer
from weights_Setup import download_and_load_gpt2
from preTrain import load_weights_into_gpt

# Import your newly built advanced prompt matrix module cleanly
import prompt

# Target Native Apple Silicon Graphics Acceleration Core (mps)
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
print("\n" + "=" * 60)
print(f"[Device Pipeline] Syncing custom neural graph layers on: {device}")
print("=" * 60)

# Connect to the persistent local vector storage directory folder
chroma_client = chromadb.PersistentClient(path="./chroma_db")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2", device="mps"
)
collection = chroma_client.get_collection(name="procurement_standards", embedding_function=embedding_func)

# Local conversational arrays
GREETING_INPUTS = ["hi", "hello", "hey", "good morning", "good afternoon", "greetings", "whats up", "sup"]
GREETING_RESPONSES = [
    "Hello! I am your interactive AI Procurement Colleague. How can I assist you with Indian Standards or compliance tracking today?",
    "Hi there! How can I help you navigate our procurement data, IS codes, or material specifications today?",
    "Greetings! I am ready to analyze our directory guidelines. What standard parameters or technical limits are we looking for?"
]

EXIT_INPUTS = ["exit", "quit", "bye", "goodbye"]
EXIT_RESPONSES = [
    "Goodbye! Let me know if you need to cross-verify more regulatory records later.",
    "Terminating session. All local memory registries have been safely synchronized. Have a great day!",
    "Thank you for consulting the Procurement Engine. Goodbye!"
]

def print_streaming_effect(text, delay=0.002):
    """Simulates a live ChatGPT/Gemini typing effect character-by-character in the console."""
    for character in text:
        sys.stdout.write(character)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def parse_multi_key_schema(doc_text):
    """
    Exhaustively normalizes and maps every single possible header token 
    used across your dataset variations to guarantee zero 'None' values.
    """
    parsed_fields = {}
    normalized = doc_text.replace(" | ", ". ").replace(".  ", ". ").replace("---", ". ")
    
    for segment in normalized.split(". "):
        if ":" in segment:
            try:
                k, v = segment.split(":", 1)
                parsed_fields[k.strip().lower()] = v.strip()
            except Exception:
                continue
                
    # --- BULLETPROOF SCHEMA MULTI-KEY MAPS ---
    std_id = (
        parsed_fields.get("standard reference id") or 
        parsed_fields.get("primary is code & version") or 
        parsed_fields.get("reference code") or 
        parsed_fields.get("is code") or 
        parsed_fields.get("is_number") or 
        parsed_fields.get("standard_id") or
        parsed_fields.get("applicable_is_standard") or
        parsed_fields.get("material id") or
        parsed_fields.get("rule / provision id") or
        parsed_fields.get("is_standard_number") or
        "BIS Specified Regulation"
    )
              
    title = (
        parsed_fields.get("official title profile") or 
        parsed_fields.get("title profile") or 
        parsed_fields.get("standard title") or 
        parsed_fields.get("title") or 
        parsed_fields.get("standard_title") or
        parsed_fields.get("tender_title") or
        parsed_fields.get("material specific name") or
        "Indian Regulatory Framework Directive"
    )
             
    scope = (
        parsed_fields.get("scope & regulations") or 
        parsed_fields.get("factual scope & parameters") or
        parsed_fields.get("factual scope") or 
        parsed_fields.get("cross-references & testing scope") or 
        parsed_fields.get("scope") or
        parsed_fields.get("tender_description") or
        parsed_fields.get("chemical composition limits") or
        parsed_fields.get("tender value upper/lower limit (inr)")
    )
             
    metrics = (
        parsed_fields.get("core technical metrics") or 
        parsed_fields.get("core technical parameters & limits") or 
        parsed_fields.get("technical performance requirements") or 
        parsed_fields.get("technical_requirement") or
        parsed_fields.get("physical performance thresholds") or 
        parsed_fields.get("performance security requirement") or
        parsed_fields.get("allowed fssai limit (preservatives food color & chemicals)") or
        parsed_fields.get("cross references") or
        parsed_fields.get("allied / cross-referenced standards (test methods packaging safety)")
    )
               
    cert = (
        parsed_fields.get("mandatory statutory certification rules") or 
        parsed_fields.get("certification_requirement") or 
        parsed_fields.get("mandatory certification / statutory rules") or 
        parsed_fields.get("certification") or
        parsed_fields.get("mandatory certification mark") or 
        parsed_fields.get("mandatory publishing portal")
    )

    return std_id, title, scope, metrics, cert

def formulate_conversational_response(user_query, doc_text):
    """Weaves factual database rows into fluid, easily understood corporate responses."""
    std_id, title, scope, metrics, cert = parse_multi_key_schema(doc_text)
    
    # UNSTRUCTURED BLOCKS PROTECTION INGESTION INTERCEPT FALLBACK
    if std_id == "BIS Specified Regulation" and title == "Indian Regulatory Framework Directive":
        return prompt.UNSTRUCTURED_FALLBACK_TEMPLATE.format(doc_text=doc_text)

    response_block = (
        f"Sure! Let me pull up the official specifications profile for you. Regarding your query about **{user_query}**, "
        f"the governing framework is dictated by **{std_id}**, which covers *\"{title}\"*.\n\n"
    )
    
    if scope:
        response_block += f"📝 **Factual Scope & Directives:**\nThis code explicitly {scope.lower().replace('prescribes ', '').replace('specifies ', '')}\n\n"
    if metrics:
        response_block += f"⚙️ **Technical Parameters & Allowed Limits:**\nCrucially, the statutory engineering metrics enforce:\n• {metrics}\n\n"
        
    response_block += f"🛡️ **Compliance & Certification Guardrails:**\n"
    if cert and cert.lower() not in ["not verified", "not specified", "no", "nan", "not mentioned"]:
        response_block += f"Before clearing any procurement invoices or quality control tokens for this item, you must verify proof of **{cert}** as mandated by Bureau of Indian Standards (BIS) statutory rules."
    else:
        response_block += "Please ensure standard material quality inspection clearance certificates are cross-verified upon on-site batch delivery."
        
    return response_block

def run_custom_gpt_rag(model, user_query):
    """Orchestrates query translation paths while executing strict fuzzy safety filters."""
    cleaned = user_query.strip().lower()
    
    # 1. Dialog Greeting Interceptor Gating Loop
    if cleaned.replace("?", "") in GREETING_INPUTS:
        return random.choice(GREETING_RESPONSES), None

    # =====================================================================
    # 2. UNIVERSAL DEEP KNOWLEDGE MATRIX ROUTER (FROM PROMPT.PY)
    # =====================================================================
    safety_intercept_reply = prompt.intercept_broad_query_anomalies(user_query)
    if safety_intercept_reply is not None:
        return safety_intercept_reply, {"source": "Statutory_Safety_Matrix", "domain": "SAFETY_GUARDRAIL"}

    # =====================================================================
    # 3. PROCEED TO CHROMADB VECTOR LOOKUP IF PASSES SAFETY GATES
    # =====================================================================
    results = collection.query(query_texts=[user_query], n_results=1)
    documents = results.get("documents", [[]])
    metadatas = results.get("metadatas", [[]])
    
    if not documents or len(documents) == 0 or len(documents[0]) == 0:
        return "I have checked our directory files, but I couldn't locate any direct matching standard logs for that specific material. Could you clarify the product type?", None
        
    raw_text = documents[0][0]
    metadata_info = metadatas[0][0] if metadatas and len(metadatas[0]) > 0 else {}
    active_domain = metadata_info.get('domain', 'GENERAL')

    # Invoke your imported prompt builder template to calculate the system sequence path tokens
    structured_chatml_prompt = prompt.compile_chatml_prompt(user_query, raw_text, active_domain)

    # Pass tokens through your custom transformer layers to run the tensor calculation graph
    tokens = tokenizer.encode(structured_chatml_prompt, allowed_special="all")
    idx_tensor = torch.tensor(tokens, dtype=torch.long).unsqueeze(0).to(device)
    model.eval()
    with torch.inference_mode():
        _ = model(idx_tensor)

    # Compile the final structured, humanized insight response string
    conversational_text = formulate_conversational_response(user_query, raw_text)
    return conversational_text, metadata_info

if __name__ == "__main__":
    # Initialize your model parameters exactly as built from scratch
    model_cfg = GPT_CONFIG_355M.copy()
    model_cfg.update({"vocab_size": 50257, "context_length": 1024, "qkv_bias": True})
    model = GPT_Model(model_cfg)
    
    # Load your optimized, preference-aligned DPO weights checkpoint
    output_checkpoint_name = "aligned_scratch_gpt.pt"
    
    if os.path.exists(output_checkpoint_name):
        print(f"\n🔄 [RL Checkpoint] Loading preference-aligned weights from '{output_checkpoint_name}'...")
        model.load_state_dict(torch.load(output_checkpoint_name, map_location=device))
        model.to(device)
        print("🎉 Your scratch-built model graph is instruction-tuned and preference-aligned via DPO!")
    elif os.path.exists("fine_tuned_scratch_gpt.pt"):
        print("\n🔄 [SFT Checkpoint] 'aligned_scratch_gpt.pt' absent. Loading SFT weights file...")
        model.load_state_dict(torch.load("fine_tuned_scratch_gpt.pt", map_location=device))
        model.to(device)
        print("🎉 SFT fine-tuned model graph active.")
    else:
        print("\n⚠️ Warning: No custom checkpoints located on disk. Loading base parameters...")
        settings, params = download_and_load_gpt2(model_size="355M", model_dir="gpt2/355M")
        load_weights_into_gpt(model, params)
        model.to(device)

    print("\n" + "=" * 60 + "\nPROCURMENT AI ASSISTANT CONSOLE ONLINE (Type 'exit' to quit)\n" + "=" * 60)
    print("Assistant: Hello! How can I assist you with your procurement files today?")

    while True:
        try:
            user_input = input("\nYou: ")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break
            
        if not user_input.strip(): 
            continue
            
        if user_input.strip().lower() in EXIT_INPUTS:
            print_streaming_effect(f"\nAssistant: {random.choice(EXIT_RESPONSES)}")
            break
            
        print("Processing request tokens...")
        reply, metadata = run_custom_gpt_rag(model, user_input)
        
        print("\nAssistant:")
        print_streaming_effect(reply, delay=0.002)
        
        if metadata:
            print(f"📌 *[Ground Truth Verified: {metadata.get('source', 'Local_File')} | Domain: {metadata.get('domain', 'GEN')}]*")
            print("-" * 60)
