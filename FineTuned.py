import os
import json
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm

# Import your scratch-built structural model layouts cleanly
from GPT_Schema import GPT_Model, GPT_CONFIG_355M, tokenizer
from weights_Setup import download_and_load_gpt2
from preTrain import load_weights_into_gpt

# Direct tensor calculations natively onto Apple Silicon GPU cores
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
print("\n" + "=" * 60)
print(f"🚀 INITIALIZING HARDWARE-ACCELERATED FINE-TUNING PIPELINE")
print(f"[Core] Target Graphics Layer Activated: {device}")
print("=" * 60)

class ProcurementSFTDataset(Dataset):
    """
    Loads compiled multi-domain conversation turns and masks user prompts 
    with -100 so the model optimizes solely for compliance responses.
    """
    def __init__(self, jsonl_path, tokenizer, max_length=256):
        self.input_ids = []
        self.target_ids = []
        # Fallback to standard GPT-2 End-of-Text token index if scalar attribute absent
        eos_id = tokenizer.eot_token if hasattr(tokenizer, "eot_token") else 50256

        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                record = json.loads(line)
                messages = record.get("messages", [])
                if len(messages) < 3: continue

                # Unpack and map message roles safely
                system_content, user_content, assistant_content = "", "", ""
                for msg in messages:
                    if msg.get("role") == "system": system_content = msg.get("content", "")
                    elif msg.get("role") == "user": user_content = msg.get("content", "")
                    elif msg.get("role") == "assistant": assistant_content = msg.get("content", "")

                if not system_content or not user_content or not assistant_content: continue

                # Wrap dialogues into standard formatting tokens compatible with the base config
                prompt_str = f"<|endoftext|>system\n{system_content}<|endoftext|>\n<|endoftext|>user\n{user_content}<|endoftext|>\n<|endoftext|>assistant\n"
                response_str = f"{assistant_content}<|endoftext|>"

                prompt_tokens = tokenizer.encode(prompt_str, allowed_special="all")
                response_tokens = tokenizer.encode(response_str, allowed_special="all")
                combined_tokens = prompt_tokens + response_tokens

                if len(combined_tokens) > max_length:
                    combined_tokens = combined_tokens[:max_length]

                # --- EXTRACT PROMPT OVERLAP BOUNDS FOR MASKING ---
                prompt_len = min(len(prompt_tokens), max_length)
                # Injected -100 arrays command PyTorch to drop these indices from backpropagation
                target_tokens = [-100] * prompt_len + combined_tokens[prompt_len:]

                # Pad sequences to maintain strict fixed tensor shapes
                pad_len = max_length - len(combined_tokens)
                if pad_len > 0:
                    combined_tokens = combined_tokens + [eos_id] * pad_len
                    target_tokens = target_tokens + [-100] * pad_len

                # Frame inputs (t) and targets (t+1) offset sequences cleanly
                self.input_ids.append(torch.tensor(combined_tokens[:-1], dtype=torch.long))
                self.target_ids.append(torch.tensor(target_tokens[1:], dtype=torch.long))

    def __len__(self): return len(self.input_ids)
    def __getitem__(self, idx): return self.input_ids[idx], self.target_ids[idx]

def execute_supervised_fine_tuning(jsonl_path, epochs=3, batch_size=2, lr=3e-5):
    """
    Spins up the backpropagation pipeline to optimize attention matrices 
    on the master instruction dataset.
    """
    # Initialize your 355M model configurations precisely
    model_cfg = GPT_CONFIG_355M.copy()
    model_cfg.update({"vocab_size": 50257, "context_length": 1024, "qkv_bias": True})
    model = GPT_Model(model_cfg)
    
    print("\n[Weights] Hydrating your custom scratch-built layers with pre-trained matrices...")
    settings, params = download_and_load_gpt2(model_size="355M", model_dir="gpt2/355M")
    load_weights_into_gpt(model, params)
    model.to(device)

    # Configure optimization loops with structural gradient tracking weights decay
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    
    # Instantiate SFT data stream loaders
    train_dataset = ProcurementSFTDataset(jsonl_path, tokenizer, max_length=256)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, drop_last=True)
    
    print(f"\n⚡ Starting Gradient Descents across {len(train_dataset)} conversation parameters...")

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs}")
        
        for step, (inputs, targets) in enumerate(pbar):
            inputs, targets = inputs.to(device), targets.to(device)
            
            optimizer.zero_grad()
            logits = model(inputs)
            
            # Collapse tensor layouts to evaluate flat 2D Cross-Entropy scores safely
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)), 
                targets.view(-1), 
                ignore_index=-100  # Explicit commands to skip masked prompt tokens
            )
            
            loss.backward()
            # Gradient clipping guardrail to stop weight fracturing issues
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            total_loss += loss.item()
            pbar.set_postfix({"batch_loss": f"{loss.item():.4f}"})
            
        mean_loss = total_loss / len(train_loader)
        print(f"📊 Epoch {epoch+1} Complete. Mean Cross-Entropy Loss: {mean_loss:.4f}")

    output_checkpoint_name = "fine_tuned_scratch_gpt.pt"
    torch.save(model.state_dict(), output_checkpoint_name)
    print("\n" + "=" * 60)
    print(f"🎉 SUCCESS! Optimized weights serialized safely to: '{output_checkpoint_name}'")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    target_dataset = "master_sft_dataset.jsonl"
    
    if os.path.exists(target_dataset):
        execute_supervised_fine_tuning(target_dataset, epochs=3, batch_size=2)
    else:
        print(f"❌ Execution Failure: Missing target file '{target_dataset}'.")
        print("Please run 'build_sft_dataset.py' to generate your data lines first.")
