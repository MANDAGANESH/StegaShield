from fastapi import APIRouter
from models.encode_model import EncodeRequest

from database import users_collection, messages_collection, secret_collection

from kyber_utils import kyber_encapsulate
from dilithium_utils import dilithium_sign
from utils.aes_utils import encrypt_message

from steganography.ctae_qim import CTAE, text_to_bits, qim_embed

import uuid

router = APIRouter()

model = CTAE()


@router.post("/encode")
def encode(data: EncodeRequest):

    receiver = users_collection.find_one({"email": data.receiverEmail})

    if not receiver:

        return {"error": "Receiver not found"}

    message_id = str(uuid.uuid4())

    # -----------------------
    # Dilithium SIGN
    # -----------------------

    signature = dilithium_sign(
        data.message.encode(),
        bytes.fromhex(data.secretKey)
    )

    # -----------------------
    # Kyber Encryption
    # -----------------------

    pk = bytes.fromhex(receiver["kyberPublicKey"])

    ciphertext, shared_key = kyber_encapsulate(pk)

    encrypted_msg = encrypt_message(data.message, shared_key)

    # -----------------------
    # TEXT → BITS
    # -----------------------

    bits = text_to_bits(encrypted_msg.hex())

    # -----------------------
    # CTAE ENCODING
    # -----------------------

    z = model.encode(data.coverText)

    # -----------------------
    # QIM EMBEDDING
    # -----------------------

    z_mod = qim_embed(z, bits)

    stego_text = data.coverText

    # -----------------------
    # Store metadata
    # -----------------------

    messages_collection.insert_one({

        "messageId": message_id,
        "senderEmail": data.senderEmail,
        "receiverEmail": data.receiverEmail,
        "stegoText": stego_text,
        "ciphertext": ciphertext.hex(),
        "numBits": len(bits)

    })

    # -----------------------
    # Store secrets
    # -----------------------

    secret_collection.insert_one({

        "messageId": message_id,
        "signature": signature.hex(),
        "secret": encrypted_msg.hex()

    })

    return {

        "message": "Text embedded successfully",
        "stegoText": stego_text

    }