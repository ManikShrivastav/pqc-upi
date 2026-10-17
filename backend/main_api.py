# backend/main_api.py

import os
import json
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Import system modules from parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84PhysicalQuantumChannel
from cbs import CoreBankingSystem

app = FastAPI(title="PQC-UPI Core Banking API Gateway")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = MobilePaymentClient(device_id="IMEI-FASTAPI-NODE")
gateway = PaymentGateway()
cbs = CoreBankingSystem()

class PaymentRequest(BaseModel):
    payee_vpa: str
    amount: float
    fiber_length_km: float = 15.0
    tamper_payload: bool = False
    simulate_replay: bool = False
    eavesdropper_active: bool = False

@app.get("/api/health")
def health_check():
    return {"status": "ONLINE", "tier1_alg": "ML-DSA-44 / ML-KEM-512", "tier2_alg": "BB84 QKD"}

@app.post("/api/process-payment")
def process_payment(req: PaymentRequest):
    # 1. Client Constructs & Signs Payload
    payload = client.construct_and_sign_transaction(req.payee_vpa, req.amount)
    
    if req.tamper_payload:
        payload["amount"] = 99999.00  # Inject MitM alteration

    # 2. ML-KEM Encapsulation
    gw_kem_pk = gateway.get_kem_public_key()
    c_kem, aes_nonce, enc_payload = client.encrypt_payload_with_kem(payload, gw_kem_pk)

    if req.simulate_replay:
        # Submit once to fill cache, then submit again
        gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)

    # 3. Gateway Decrypt & Validate
    is_valid, status_msg, req_pin, dec_payload = gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)

    if not is_valid:
        return {
            "success": False,
            "stage": "GATEWAY_VALIDATION",
            "message": status_msg,
            "qber": None,
            "settlement": None
        }

    # 4. BB84 Interbank QKD Exchange
    qkd = BB84PhysicalQuantumChannel(num_photons=2048, fiber_length_km=req.fiber_length_km)
    qkd_key, qber, qkd_success = qkd.execute_key_exchange(eavesdropper_active=req.eavesdropper_active)

    if not qkd_success:
        return {
            "success": False,
            "stage": "QKD_KEY_EXCHANGE",
            "message": f"INTERBANK_LINK_ABORTED (QBER: {qber*100:.2f}%)",
            "qber": round(qber * 100, 2),
            "settlement": None
        }

    # 5. CBS Interbank Settlement
    clearing_msg = json.dumps({"payee_vpa": dec_payload["payee_vpa"], "amount": dec_payload["amount"]}).encode()
    aes_nonce_cbs = os.urandom(12)
    ciphertext_cbs = AESGCM(qkd_key).encrypt(aes_nonce_cbs, clearing_msg, None)

    settlement = cbs.process_settlement(ciphertext_cbs, aes_nonce_cbs, qkd_key, sender_vpa="user@upi")

    if settlement["status"] == "FAILED_INSUFFICIENT_FUNDS":
        return {
            "success": False,
            "stage": "CBS_SETTLEMENT",
            "message": f"TRANSACTION_REJECTED: Insufficient Funds (Available: ₹{settlement['sender_balance']:.2f}, Requested: ₹{settlement['requested_amount']:.2f})",
            "qber": round(qber * 100, 2),
            "settlement": settlement
        }

    return {
        "success": True,
        "stage": "SETTLED",
        "message": "TRANSACTION_SETTLED_SUCCESSFULLY",
        "qber": round(qber * 100, 2),
        "settlement": settlement
    }