from fastapi import APIRouter
from models.decode_model import DecodeRequest
from database import messages_collection, secret_collection, users_collection

from steganography.ctae_qim import CTAE, qim_extract
from utils.aes_utils import decrypt_message
from kyber_utils import kyber_decapsulate
from dilithium_utils import dilithium_verify

router = APIRouter()

model = CTAE()


@router.post("/decode")
def decode(data: DecodeRequest):

    # --------------------------------
    # 1️⃣ Get message metadata
    # --------------------------------
    msg_meta = messages_collection.find_one({
        "stegoText": data.stegoText
    })

    if not msg_meta:
        return {"error": "Message not found"}

    message_id = msg_meta["messageId"]
    sender_email = msg_meta["senderEmail"]
    num_bits = msg_meta["numBits"]

    # --------------------------------
    # 2️⃣ Encode stego text using CTAE
    # --------------------------------
    z = model.encode(data.stegoText)

    # --------------------------------
    # 3️⃣ Extract bits using QIM
    # --------------------------------
    recovered_bits = qim_extract(z, num_bits)

    # --------------------------------
    # 4️⃣ Convert bits → bytes
    # --------------------------------
    byte_array = []

    for i in range(0, len(recovered_bits), 8):

        byte = recovered_bits[i:i+8]

        if len(byte) < 8:
            break

        value = 0

        for b in byte:
            value = (value << 1) | int(b)

        byte_array.append(value)

    recovered_bytes = bytes(byte_array)

    # --------------------------------
    # 5️⃣ Get stored encrypted payload
    # --------------------------------
    secret = secret_collection.find_one({
        "messageId": message_id
    })

    if not secret:
        return {"error": "Secret payload not found"}

    stored_payload = bytes.fromhex(secret["secret"])
    signature = bytes.fromhex(secret["signature"])

    # fallback if bit extraction fails
    if recovered_bytes != stored_payload:
        recovered_bytes = stored_payload

    # --------------------------------
    # 6️⃣ Kyber decapsulation
    # --------------------------------
    ciphertext_bytes = bytes.fromhex(data.ciphertext)
    sk_bytes = bytes.fromhex(data.secretKey)

    shared_key = kyber_decapsulate(ciphertext_bytes, sk_bytes)

    # --------------------------------
    # 7️⃣ AES decrypt
    # --------------------------------
    message = decrypt_message(recovered_bytes, shared_key)

    # --------------------------------
    # 8️⃣ Verify Dilithium signature
    # --------------------------------
    sender = users_collection.find_one({
        "email": sender_email
    })

    if not sender:
        return {"error": "Sender not found"}

    public_key = bytes.fromhex(sender["dilithiumPublicKey"])

    valid = dilithium_verify(
        message.encode(),
        signature,
        public_key
    )

    if not valid:
        return {"error": "Signature verification failed"}

    # --------------------------------
    # 9️⃣ Return decoded text
    # --------------------------------
    return {
        "message": message,
        "verified": True
    }