import torch
import torch.nn as nn
import torch.nn.functional as F

from transformers import AutoModel, AutoTokenizer

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")


class CTAE(nn.Module):

    def __init__(self):

        super().__init__()

        self.encoder = AutoModel.from_pretrained("bert-base-uncased")

        self.proj = nn.Linear(768, 768)

    def encode(self, text):

        inputs = tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True
        ).to(device)

        outputs = self.encoder(**inputs)

        cls = outputs.last_hidden_state[:,0,:]

        z = self.proj(cls)

        return F.normalize(z, dim=-1)


# TEXT → BITS
def text_to_bits(text):

    bits = ''.join(format(ord(c),'08b') for c in text)

    return torch.tensor([int(b) for b in bits], dtype=torch.float32)


# BITS → TEXT
def bits_to_text(bits):

    if isinstance(bits, torch.Tensor):

        bits = bits.cpu().numpy()

    chars = []

    for i in range(0, len(bits), 8):

        byte = bits[i:i+8]

        if len(byte) < 8:
            break

        byte_str = ''.join(str(int(b)) for b in byte)

        chars.append(chr(int(byte_str,2)))

    return ''.join(chars)


# QIM EMBEDDING
def qim_embed(z, secret_bits, delta=0.05):

    z_mod = z.clone()

    k = min(len(secret_bits), z.size(1))

    for i in range(k):

        value = z_mod[0,i]

        q = torch.floor(value / delta)

        z_mod[0,i] = delta*q + (delta/2.0)*secret_bits[i]

    return z_mod


# QIM EXTRACTION
def qim_extract(z, num_bits, delta=0.05):

    bits=[]

    for i in range(num_bits):

        value=z[0,i]

        remainder=value-delta*torch.floor(value/delta)

        bit=1 if remainder>(delta/4) else 0

        bits.append(bit)

    return bits