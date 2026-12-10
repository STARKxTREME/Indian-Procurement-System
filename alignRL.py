import os
import json
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm

# Import your native scratch-built model layout configurations cleanly
from GPT_Schema import GPT_Model, GPT_CONFIG_355M, tokenizer

# Direct tensor tracking operations natively to your Apple Silicon graphics cores
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
print("\n" + "=" * 60)
print(f"🚀 INITIALIZING PARALLEL DPO REINFORCEMENT LEARNING ENGINE")
print(f"[Core] Hardware Accelerator Target: {device}")
print("=" * 60)

class DPOPreferenceDataset(Dataset):
    """
    Tokenizes conversational entries by isolating the prompt, the professional 
    response (chosen), and the hallucinated or loop failure text (rejected).
    """
    def __init__(self, jsonl_path, tokenizer, max_length=128):
        self.prompt_tokens = []
        self.chosen_tokens = []
        self.rejected_tokens = []
        pad_id = 50256 # Default GPT-2 End-of-Text token boundary pool scalar

        if not os.path.exists(jsonl_path):
            raise FileNotFoundError(f"Preference dataset file '{jsonl_path}' not found on disk.")

        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                record = json.loads(line)
                messages = record.get("messages", [])
                if len(messages) < 3: continue

                # FIXED: Secure dictionary key unpacking loop to extract nested object contents safely
                sys_instruct, user_query, chosen_ans = "", "", ""
                for msg in messages:
                    role = msg.get("role")
                    content = msg.get("content", "")
                    if role == "system": sys_instruct = content
                    elif role == "user": user_query = content
                    elif role == "assistant": chosen_ans = content

                if not sys_instruct or not user_query or not chosen_ans:
                    continue
                
                # Mock a repetitive/generic token block as the "rejected" example for this question
                rejected_ans = (
                    "Regarding your request, our repository parameters index is unaligned. "
                    "Please search Google or install background packages. Canned Guava specifications apply."
                )

                # Format the text using the exact prompt structures your model understands
                prompt_str = f"<|endoftext|>system\n{sys_instruct}<|endoftext|>\n<|endoftext|>user\n{user_query}<|endoftext|>\n<|endoftext|>assistant\n"
                chosen_str = f"{chosen_ans}<|endoftext|>"
                rejected_str = f"{rejected_ans}<|endoftext|>"

                p_tok = tokenizer.encode(prompt_str, allowed_special="all")
                c_tok = tokenizer.encode(chosen_str, allowed_special="all")
                r_tok = tokenizer.encode(rejected_str, allowed_special="all")

                # Pad sequences to match fixed vector matrix lengths
                p_tok = (p_tok + [pad_id] * max_length)[:max_length]
                c_tok = (c_tok + [pad_id] * max_length)[:max_length]
                r_tok = (r_tok + [pad_id] * max_length)[:max_length]

                self.prompt_tokens.append(torch.tensor(p_tok, dtype=torch.long))
                self.chosen_tokens.append(torch.tensor(c_tok, dtype=torch.long))
                self.rejected_tokens.append(torch.tensor(r_tok, dtype=torch.long))

    def __len__(self): return len(self.prompt_tokens)
    def __getitem__(self, idx): 
        return self.prompt_tokens[idx], self.chosen_tokens[idx], self.rejected_tokens[idx]

def run_dpo_preference_alignment(dataset_path, epochs=3, beta=0.1, lr=5e-6):
    """
    Computes Direct Preference Optimization losses to align model responses 
    without needing separate critic or reward network frameworks.
    """
    model_cfg = GPT_CONFIG_355M.copy()
    model_cfg.update({"vocab_size": 50257, "context_length": 1024, "qkv_bias": True})
    
    # 1. Instantiate the Active Learning Policy Model Layer Graph
    model = GPT_Model(model_cfg)
    if os.path.exists("fine_tuned_scratch_gpt.pt"):
        print("[RL Engine] Loading your SFT fine-tuned base snapshot parameters...")
        model.load_state_dict(torch.load("fine_tuned_scratch_gpt.pt", map_location=device))
    model.to(device)
    
    # 2. Instantiate the Frozen Reference Model Twin (Tethers mathematical boundaries)
    ref_model = GPT_Model(model_cfg)
    if os.path.exists("fine_tuned_scratch_gpt.pt"):
        ref_model.load_state_dict(torch.load("fine_tuned_scratch_gpt.pt", map_location=device))
    ref_model.to(device)
    ref_model.eval()

    # Use a highly conservative learning rate to prevent structural weight collapse
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    
    dataset = DPOPreferenceDataset(dataset_path, tokenizer, max_length=128)
    loader = DataLoader(dataset, batch_size=1, shuffle=True)
    
    print(f"\n🤖 Starting Direct Preference Optimization (RL Alignment) on layer: {device}...")
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        pbar = tqdm(loader, desc=f"Alignment Epoch {epoch+1}/{epochs}")
        
        for step, (prompts, chosen, rejected) in enumerate(pbar):
            prompts, chosen, rejected = prompts.to(device), chosen.to(device), rejected.to(device)
            optimizer.zero_grad()
            
            # Forward sweeps over active policy network paths
            c_logits = model(torch.cat([prompts, chosen], dim=1))[:, -chosen.size(1):, :]
            r_logits = model(torch.cat([prompts, rejected], dim=1))[:, -rejected.size(1):, :]
            
            # Forward sweeps over frozen reference baseline loops
            with torch.no_grad():
                ref_c_logits = ref_model(torch.cat([prompts, chosen], dim=1))[:, -chosen.size(1):, :]
                ref_r_logits = ref_model(torch.cat([prompts, rejected], dim=1))[:, -rejected.size(1):, :]
                
            # Compute token log probability densities across targets
            c_logps = torch.gather(F.log_softmax(c_logits, dim=-1), dim=-1, index=chosen.unsqueeze(-1)).squeeze(-1).sum(-1)
            r_logps = torch.gather(F.log_softmax(r_logits, dim=-1), dim=-1, index=rejected.unsqueeze(-1)).squeeze(-1).sum(-1)
            
            ref_c_logps = torch.gather(F.log_softmax(ref_c_logits, dim=-1), dim=-1, index=chosen.unsqueeze(-1)).squeeze(-1).sum(-1)
            ref_r_logps = torch.gather(F.log_softmax(ref_r_logits, dim=-1), dim=-1, index=rejected.unsqueeze(-1)).squeeze(-1).sum(-1)
            
            # The Core DPO Loss Equation: Rewards chosen targets over rejected outputs
            policy_ratio = c_logps - r_logps
            reference_ratio = ref_c_logps - ref_r_logps
            loss = -F.logsigmoid(beta * (policy_ratio - reference_ratio)).mean()
            
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            total_loss += loss.item()
            pbar.set_postfix({"loss": f"{loss.item():.4f}"})
            
        print(f"📊 Alignment Epoch {epoch+1} Complete. Mean Loss: {total_loss/len(loader):.4f}")
        
    output_rl_checkpoint = "aligned_scratch_gpt.pt"
    torch.save(model.state_dict(), output_rl_checkpoint)
    print("\n" + "=" * 60)
    print(f"🎉 SUCCESS! Custom weights aligned via Preference RL!")
    print(f"💾 Checkpoint snapshot exported cleanly to: '{output_rl_checkpoint}'")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    target_dataset = "master_sft_dataset.jsonl"
    if os.path.exists(target_dataset):
        run_dpo_preference_alignment(target_dataset, epochs=3)
    else:
        print(f"❌ Error: Cannot start alignment. Run 'build_sft_dataset.py' to generate your data lines first.")
