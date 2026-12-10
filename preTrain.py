import os 
import json 
import numpy as np 
import tensorflow as tf 
import torch 
import torch.nn as nn 
import torch.nn.functional as F

def assign(left, right):     
    if left.shape != right.shape:         
        raise ValueError(f"Shape Mismatch. Model Layer: {left.shape}, Checkpoint Array: {right.shape}")     
    return nn.Parameter(torch.tensor(right))  

def load_weights_into_gpt(gpt, params):     
    # --- Token & Position Embeddings Setup ---
    gpt.pos_emb.weight = assign(gpt.pos_emb.weight, params['wpe'])     
    gpt.tok_emb.weight = assign(gpt.tok_emb.weight, params["wte"])      
    
    # Map the weight parameters layer by layer through all 24 Blocks
    for b in range(len(params["blocks"])):         
        
        # --- A. Multi-Head Attention Input Matrices (Q, K, V Split) ---
        q_w, k_w, v_w = np.split(params["blocks"][b]["attn"]["c_attn"]["w"], 3, axis=-1)         
        
        q_w = q_w.reshape(1024, 1024)
        k_w = k_w.reshape(1024, 1024)
        v_w = v_w.reshape(1024, 1024)

        gpt.transformer[b].att.w_query.weight = assign(gpt.transformer[b].att.w_query.weight, q_w.T)         
        gpt.transformer[b].att.w_keys.weight  = assign(gpt.transformer[b].att.w_keys.weight, k_w.T)         
        gpt.transformer[b].att.w_value.weight = assign(gpt.transformer[b].att.w_value.weight, v_w.T)                  
        
        # --- B. Multi-Head Attention Input Biases ---
        q_b, k_b, v_b = np.split(params["blocks"][b]["attn"]["c_attn"]["b"], 3, axis=-1)         
        
        gpt.transformer[b].att.w_query.bias = assign(gpt.transformer[b].att.w_query.bias, q_b.flatten())         
        gpt.transformer[b].att.w_keys.bias  = assign(gpt.transformer[b].att.w_keys.bias, k_b.flatten())         
        gpt.transformer[b].att.w_value.bias = assign(gpt.transformer[b].att.w_value.bias, v_b.flatten())

        # --- C. Attention Output Projections ---
        att_c_proj_w = params["blocks"][b]["attn"]["c_proj"]["w"].reshape(1024, 1024)
        gpt.transformer[b].att.out_proj.weight = assign(gpt.transformer[b].att.out_proj.weight, att_c_proj_w.T)
        gpt.transformer[b].att.out_proj.bias   = assign(gpt.transformer[b].att.out_proj.bias, params["blocks"][b]["attn"]["c_proj"]["b"].flatten())
        
        # --- D. Feed Forward Perceptron Network (MLP Block) ---
        mlp_c_fc_w = params["blocks"][b]["mlp"]["c_fc"]["w"].reshape(1024, 4096)
        gpt.transformer[b].feed_forward.layer[0].weight = assign(gpt.transformer[b].feed_forward.layer[0].weight, mlp_c_fc_w.T)
        gpt.transformer[b].feed_forward.layer[0].bias   = assign(gpt.transformer[b].feed_forward.layer[0].bias, params["blocks"][b]["mlp"]["c_fc"]["b"].flatten())
        
        mlp_c_proj_w = params["blocks"][b]["mlp"]["c_proj"]["w"].reshape(4096, 1024)
        gpt.transformer[b].feed_forward.layer[2].weight = assign(gpt.transformer[b].feed_forward.layer[2].weight, mlp_c_proj_w.T)
        gpt.transformer[b].feed_forward.layer[2].bias   = assign(gpt.transformer[b].feed_forward.layer[2].bias, params["blocks"][b]["mlp"]["c_proj"]["b"].flatten())
        
        # --- E. Block Layer Normalizations ---
        gpt.transformer[b].norm1.scale = assign(gpt.transformer[b].norm1.scale, params["blocks"][b]["ln_1"]["g"])
        gpt.transformer[b].norm1.shift = assign(gpt.transformer[b].norm1.shift, params["blocks"][b]["ln_1"]["b"])
        gpt.transformer[b].norm2.scale = assign(gpt.transformer[b].norm2.scale, params["blocks"][b]["ln_2"]["g"])
        gpt.transformer[b].norm2.shift = assign(gpt.transformer[b].norm2.shift, params["blocks"][b]["ln_2"]["b"])
        
    # --- Final Output Blocks Normalization Layer ---
    gpt.final_norm.scale = assign(gpt.final_norm.scale, params["g"])
    gpt.final_norm.shift = assign(gpt.final_norm.shift, params["b"])
    
    # --- Output Language Head Block ---
    gpt.out_head.weight = gpt.tok_emb.weight

def generate(model, idx, max_new_tokens, context_size, temperature=1.0, top_k=None, eos_id=None):
    for _ in range(max_new_tokens):
        idx_cond = idx[:, -context_size:]
        with torch.no_grad():
            logits = model(idx_cond)
        
        logits = logits[:, -1, :] 

        if temperature == 0.0:
            idx_next = torch.argmax(logits, dim=-1, keepdim=True)
        else:
            logits = logits / temperature
            if top_k is not None:
                top_logits, _ = torch.topk(logits, top_k, dim=-1)
                min_val = top_logits[:, -1:] 
                logits = torch.where(
                    logits < min_val, 
                    torch.tensor(float("-inf")).to(logits.device), 
                    logits
                )
            
            probas = torch.softmax(logits, dim=-1)
            idx_next = torch.multinomial(probas, num_samples=1)
        
        # --- FIXED: ABSOLUTE SAFE SCALAR EVALUATION (BYPASSES PYTORCH .ALL() BLOCKS) ---
        if eos_id is not None:
            # Safely extract the integer value from the 2D next-token tensor
            next_token_scalar = int(idx_next[0, 0].item())
            
            # Extract the integer value from the eos_id (whether it is passed as a list, tensor, or scalar)
            if isinstance(eos_id, (list, tuple)):
                target_eos_scalar = int(eos_id[0])
            elif hasattr(eos_id, "item"):
                target_eos_scalar = int(eos_id.item())
            else:
                target_eos_scalar = int(eos_id)
                
            # Run a plain primitive integer match to safely trigger the sequence break
            if next_token_scalar == target_eos_scalar:
                break

        idx = torch.cat((idx, idx_next), dim=1)
        
    return idx
