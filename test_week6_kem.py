# test_week6_kem.py

import os
import json
import time
from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84PhysicalQuantumChannel
from cbs import CoreBankingSystem

def test_full_pqc_pipeline():
    print("==========================================================================")
    print(" WEEK 6 PART 1: ML-KEM-512 TRANSPORT + ML-DSA-44 SIGNATURE TEST           ")
    print("==========================================================================")

    client = MobilePaymentClient(device_id="IMEI-QUANTUM-SAFE-001")
    gateway = PaymentGateway()
    qkd = BB84PhysicalQuantumChannel(num_photons=1024, fiber_length_km=10.0)
    cbs = CoreBankingSystem()

    # Step 1: Client gets Gateway's ML-KEM Public Key
    gw_kem_pk = gateway.get_kem_public_key()
    print(f"[+] Client fetched Gateway ML-KEM Public Key ({len(gw_kem_pk)} bytes)")

    # Step 2: Client constructs and signs context payload
    raw_payload = client.construct_and_sign_transaction("merchant@upi", 450.00)
    print("[+] Client signed context payload with ML-DSA-44")

    # Step 3: Client encapsulates shared transport key & encrypts payload with ML-KEM
    ciphertext_kem, aes_nonce, encrypted_payload = client.encrypt_payload_with_kem(
        raw_payload, gw_kem_pk
    )
    print(f"[+] Client encrypted payload with ML-KEM-512 (KEM Ciphertext: {len(ciphertext_kem)} bytes)")

    # Step 4: Gateway decapsulates transport key, decrypts payload, and verifies signature
    is_valid, status, req_pin, decrypted_payload = gateway.decrypt_and_validate_request(
        ciphertext_kem, aes_nonce, encrypted_payload
    )
    print(f"[+] Gateway Processing: Status = '{status}' | Valid = {is_valid}")
    assert is_valid, "Gateway processing failed!"

    # Step 5: Interbank BB84 QKD Key Exchange
    qkd_key, qber, qkd_ok = qkd.execute_key_exchange(eavesdropper_active=False)
    print(f"[+] Interbank QKD: QBER = {qber*100:.2f}% | Key Established = {qkd_ok}")
    assert qkd_ok, "QKD Key exchange failed!"

    # Step 6: Core Banking Settlement
    clearing_msg = json.dumps({
        "payee_vpa": decrypted_payload["payee_vpa"], 
        "amount": decrypted_payload["amount"]
    }).encode()
    aes_nonce_cbs = os.urandom(12)
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    aesgcm = AESGCM(qkd_key)
    ciphertext_cbs = aesgcm.encrypt(aes_nonce_cbs, clearing_msg, None)

    settlement = cbs.process_settlement(ciphertext_cbs, aes_nonce_cbs, qkd_key)
    print(f"[+] CBS Settlement: Status = {settlement['status']} | New Balance = ₹{settlement['sender_balance']:.2f}")

    print("\n==========================================================================")
    print(" SUCCESS: END-TO-END HYBRID QUANTUM-SAFE PAYMENT COMPLETE!                ")
    print("==========================================================================")

if __name__ == "__main__":
    test_full_pqc_pipeline()