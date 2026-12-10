import os
import torch

# Import model architecture, configs, and tokenizer
from GPT_Schema import GPT_Model, GPT_CONFIG_355M, tokenizer
from preTrain import generate
from prompt import PROCUREMENT_ASSISTANT_SYSTEM_PROMPT

# =====================================================================
# 1. HARDWARE ACCELERATOR SETUP
# =====================================================================
if torch.cuda.is_available():
    device = torch.device("cuda")
elif torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")

print(f"[Device] Running on target compute platform: {device}")


# =====================================================================
# 2. INTERACTIVE HUMANIZED ASSISTANT INFERENCE PIPELINE
# =====================================================================
def ask_humanized_assistant(model, user_query, max_new_tokens=150, temperature=0.5, top_k=40):
    """
    Invokes the fine-tuned assistant using natural temperature settings for conversational tone.
    """
    formatted_input = (
        f"<|im_start|>system\n{PROCUREMENT_ASSISTANT_SYSTEM_PROMPT}<|im_end|>\n"
        f"<|im_start|>user\n{user_query}<|im_end|>\n"
        f"<|im_start|>assistant\n"
    )

    input_tokens = tokenizer.encode(formatted_input, allowed_special="all")
    idx = torch.tensor(input_tokens, dtype=torch.long).unsqueeze(0).to(device)

    model.eval()
    with torch.inference_mode():
        generated_indices = generate(
            model=model,
            idx=idx,
            max_new_tokens=max_new_tokens,
            context_size=1024,
            temperature=temperature,
            top_k=top_k,
            eos_id=tokenizer.encode("<|endoftext|>", allowed_special={'<|endoftext|>'})[0]
        )

    decoded = tokenizer.decode(generated_indices.squeeze(0).tolist())

    if "<|im_start|>assistant\n" in decoded:
        response = decoded.split("<|im_start|>assistant\n")[-1]
    else:
        response = decoded

    for token in ["<|endoftext|>", "<|im_end|>"]:
        response = response.replace(token, "")

    return response.strip()


# =====================================================================
# 3. MAIN INTERACTIVE EXECUTION LOOP
# =====================================================================
if __name__ == "__main__":

    # --- Step 1: Model Initialization & Checkpoint Hydration ---
    model_cfg = GPT_CONFIG_355M.copy()
    model_cfg.update({
        "context_length": 1024,
        "qkv_bias": True,
        "n_head": 16
    })

    print("[Model] Initializing GPT-2 355M architecture...")
    model = GPT_Model(model_cfg)

    checkpoint_filepath = "gpt2_355m_humanized_assistant.pt"
    if not os.path.exists(checkpoint_filepath):
        raise FileNotFoundError(
            f"Checkpoint file '{checkpoint_filepath}' not found. "
            "Ensure training has completed and the weights file exists in the directory."
        )

    print(f"[Weights] Loading saved fine-tuned weights from '{checkpoint_filepath}'...")
    model.load_state_dict(torch.load(checkpoint_filepath, map_location=device))
    model.to(device)
    model.eval()
    print("[Weights] Model successfully loaded and ready.")

    # --- Step 2: User-Defined Input Loop ---
    print("\n" + "=" * 60)
    print("INTERACTIVE ASSISTANT READY (Type 'exit' or 'quit' to stop)")
    print("=" * 60)

    while True:
        try:
            user_query = input("\nUser: ").strip()
            if not user_query:
                continue
            if user_query.lower() in ["exit", "quit"]:
                print("Exiting assistant. Goodbye!")
                break

            reply = ask_humanized_assistant(model, user_query, temperature=0.4, max_new_tokens=150)
            print(f"Assistant: {reply}")
            print("-" * 50)

        except KeyboardInterrupt:
            print("\nExiting assistant. Goodbye!")
            break