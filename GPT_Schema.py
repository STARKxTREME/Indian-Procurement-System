import tiktoken
import torch
import torch.nn as nn
import torch.nn.functional as F

# =====================================================================
# STANDARD NATIVE GPT-2 ENCODING TOKENIZER
# =====================================================================
tokenizer = tiktoken.get_encoding("gpt2")

# =====================================================================
# SYSTEM VERIFIED ARCHITECTURE PARAMETERS
# =====================================================================
GPT_CONFIG_355M = {
    "vocab_size": 50257,       # Matches original pre-trained layer dimensions
    "context_length": 1024,    # Unified sequence framework headroom
    "emb_dim": 1024,           
    "n_head": 16,              
    "n_layer": 24,             
    "drop_rate": 0.0,          # Dropped to 0 for stable inference tracking
    "qkv_bias": True           # Inject implicit biases required for attention blocks
}

class Layer_Normalization(nn.Module):
    def __init__(self, emb_dim, eps=1e-5):
        super().__init__()
        self.eps = eps
        self.scale = nn.Parameter(torch.ones(emb_dim))
        self.shift = nn.Parameter(torch.zeros(emb_dim))

    def forward(self, x):
        mean = x.mean(dim=-1, keepdim=True)
        variance = x.var(dim=-1, keepdim=True, unbiased=False)
        norm_x = (x - mean) / torch.sqrt(variance + self.eps)
        return self.scale * norm_x + self.shift

class Feed_Forward(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.layer = nn.Sequential(
            nn.Linear(cfg['emb_dim'], 4 * cfg['emb_dim']),
            nn.GELU(), 
            nn.Linear(4 * cfg['emb_dim'], cfg['emb_dim']),
            nn.Dropout(cfg['drop_rate'])
        )
    def forward(self, x):
        return self.layer(x)
    
class MultiHeadAttention(nn.Module):
    def __init__(self, d_in, d_out, context_length, dropout, num_heads, qkv_bias=False):
        super().__init__()
        assert (d_out % num_heads == 0), 'd_out should be divisible by num_heads'

        self.d_out = d_out
        self.num_heads = num_heads
        self.head_dim = d_out // num_heads

        self.w_keys = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.w_query = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.w_value = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.dropout = nn.Dropout(dropout)
        self.out_proj = nn.Linear(d_in, d_out)
        self.out_dropout = nn.Dropout(dropout)
        self.register_buffer(
            'mask',
            torch.triu(torch.ones(context_length, context_length), diagonal=1)
        )

    def forward(self, x):
        b, num_token, d_in = x.shape

        Queries = self.w_query(x)
        Keys = self.w_keys(x)
        Values = self.w_value(x)

        Queries = Queries.view(b, num_token, self.num_heads, self.head_dim).transpose(1, 2)
        Keys = Keys.view(b, num_token, self.num_heads, self.head_dim).transpose(1, 2)
        Values = Values.view(b, num_token, self.num_heads, self.head_dim).transpose(1, 2)

        Attention_Score = Queries @ Keys.transpose(-2, -1)
        mask_bool = self.mask.bool()[:num_token, :num_token]
        Attention_Score.masked_fill_(mask_bool, -1e4) 

        Attention_weight = torch.softmax(Attention_Score / (Keys.shape[-1] ** 0.5), dim=-1)
        Attention_weight = self.dropout(Attention_weight)

        Context_vector = (Attention_weight @ Values).transpose(1, 2)
        Context_vector = Context_vector.contiguous().view(b, num_token, self.d_out)
        Context_vector = self.out_proj(Context_vector)
        return self.out_dropout(Context_vector)

class TransformerLayer(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.att = MultiHeadAttention(
            d_in=cfg['emb_dim'], d_out=cfg['emb_dim'], context_length=cfg['context_length'],
            num_heads=cfg['n_head'], dropout=cfg['drop_rate'], qkv_bias=cfg['qkv_bias']
        )
        self.feed_forward = Feed_Forward(cfg)
        self.norm1 = Layer_Normalization(cfg['emb_dim'])
        self.norm2 = Layer_Normalization(cfg['emb_dim'])
        self.Shortcut_Dropout = nn.Dropout(cfg['drop_rate'])

    def forward(self, x):
        shortcut = x
        x = self.norm1(x)
        x = self.att(x)
        x = self.Shortcut_Dropout(x)
        x = x + shortcut

        shortcut = x
        x = self.norm2(x)
        x = self.feed_forward(x)
        x = self.Shortcut_Dropout(x)
        x = x + shortcut
        return x

class GPT_Model(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.tok_emb = nn.Embedding(cfg['vocab_size'], cfg['emb_dim']) 
        self.pos_emb = nn.Embedding(cfg['context_length'], cfg['emb_dim'])
        self.drop_emb = nn.Dropout(cfg['drop_rate'])

        self.transformer = nn.Sequential(
            *[TransformerLayer(cfg) for _ in range(cfg['n_layer'])]
        )
        self.final_norm = Layer_Normalization(cfg['emb_dim'])
        self.out_head = nn.Linear(cfg['emb_dim'], cfg['vocab_size'], bias=False)
        
        # Enforce structural weight-tying configuration keys
        self.out_head.weight = self.tok_emb.weight 
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def forward(self, in_idx):
        batch_size, seq_length = in_idx.shape
        token_embedding = self.tok_emb(in_idx)
        positional_embedding = self.pos_emb(torch.arange(seq_length, device=in_idx.device))
        x = token_embedding + positional_embedding
        x = self.drop_emb(x)
        x = self.transformer(x)
        x = self.final_norm(x)
        logits = self.out_head(x)
        return logits
