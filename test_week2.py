# test_week2.py

import os
import json
import time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84QuantumChannel
from cbs import CoreBankingSystem

def test_week2_integration():
    print("==================================================")
    print(" WEEK 2 INTEGRATION TEST: ALL MODULES PIPELINE   ")
    print("==================================================")

    client = MobilePaymentClient(device_id="IMEI-88301920192")
    gateway = PaymentGateway()
    qkd = BB84QuantumChannel(num_photons=1024)
    cbs = CoreBankingSystem()

    # 1. Client Signs Transaction
    print("\n[1] Client generating context payload...")
    payload = client.construct_and_sign_transaction("merchant@upi", 750.00)
    print("    Payload created successfully.")

    # 2. Gateway Validates Payload
    print("\n[2] Gateway validating payload...")
    is_valid, msg, requires_pin = gateway.validate_client_payload(payload)
    print(f"    Status: {msg} | Requires PIN: {requires_pin}")
    assert is_valid, "Gateway validation failed!"

    # 3. Interbank BB84 QKD Key Exchange
    print("\n[3] Executing BB84 QKD key exchange...")
    qkd_key, qber, success = qkd.execute_key_exchange(eavesdropper_active=False)
    print(f"    QBER: {qber*100:.2f}% | Key Exchange Success: {success}")
    assert success, "QKD Key exchange failed!"

    # 4. Interbank Settlement Encryption & Processing
    print("\n[4] Encrypting and settling transaction with CBS...")
    clearing_msg = json.dumps({"payee_vpa": payload["payee_vpa"], "amount": payload["amount"]}).encode()
    aes_nonce = os.urandom(12)
    aesgcm = AESGCM(qkd_key)
    ciphertext = aesgcm.encrypt(aes_nonce, clearing_msg, None)

    settlement = cbs.process_settlement(ciphertext, aes_nonce, qkd_key)
    print(f"    Settlement Status: {settlement['status']}")
    print(f"    Sender New Balance: ₹{settlement['sender_balance']:.2f}")
    print(f"    Merchant New Balance: ₹{settlement['payee_balance']:.2f}")

    print("\n[SUCCESS] Week 2 Core Architecture Integrated Successfully!")

if __name__ == "__main__":
    test_week2_integration()