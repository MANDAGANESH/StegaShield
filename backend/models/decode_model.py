from pydantic import BaseModel

class DecodeRequest(BaseModel):

    stegoText: str
    ciphertext: str
    secretKey: str