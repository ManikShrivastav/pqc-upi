# main.py

import os
import json
import time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84QuantumChannel
from cbs import CoreBankingSystem


def run_successful_transaction_demo():
    print("\n=======================================================")
    print(" SCENARIO 1: Standard Frictionless PQC-UPI Payment")
    print("=======================================================")

    # Initialize all 4 core modules
    client = MobilePaymentClient(device_id="IMEI-88301920192")
    gateway = PaymentGateway()
    qkd = BB84QuantumChannel(num_photons=1024, noise_level=0.015)
    cbs = CoreBankingSystem()

    # Step 1: Mobile App constructs & signs payload (₹500 payment)
    start_time = time.time()
    payload = client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=500.00)
    print(f"[+] Step 1: Client Payload Generated in {(time.time() - start_time)*1000:.2f} ms")

    # Step 2: Gateway Verification
    is_valid, msg, requires_pin = gateway.validate_client_payload(payload)
    print(f"[+] Step 2: Gateway Verification Result: {msg} | Requires PIN: {requires_pin}")
    assert is_valid and not requires_pin, "Gateway validation failed!"

    # Step 3: BB84 QKD Link Execution
    qkd_key, qber, success = qkd.execute_key_exchange(eavesdropper_active=False)
    print(f"[+] Step 3: Interbank BB84 QKD Complete: QBER = {qber*100:.2f}% | Key Exchanged = {success}")
    assert success, "QKD exchange failed!"

    # Step 4: AES-256-GCM Interbank Encrypted Settlement
    clearing_msg = json.dumps({"payee_vpa": payload["payee_vpa"], "amount": payload["amount"]}).encode()
    aes_nonce = os.urandom(12)
    aesgcm = AESGCM(qkd_key)
    ciphertext = aesgcm.encrypt(aes_nonce, clearing_msg, None)

    settlement = cbs.process_settlement(ciphertext, aes_nonce, qkd_key)
    print(f"[+] Step 4: CBS Settlement Status: {settlement['status']}")
    print(f"    Sender New Balance: ₹{settlement['sender_balance']:.2f}")
    print(f"    Merchant New Balance: ₹{settlement['payee_balance']:.2f}")


def run_attack_simulations_demo():
    print("\n=======================================================")
    print(" SCENARIO 2: System Attack & Defense Simulations")
    print("=======================================================")

    client = MobilePaymentClient(device_id="IMEI-88301920192")
    gateway = PaymentGateway()
    qkd = BB84QuantumChannel(num_photons=1024, noise_level=0.015)

    # --- Test A: Man-in-the-Middle Payload Modification ---
    print("\n--- Test A: Man-in-the-Middle Amount Modification ---")
    payload = client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=100.00)
    
    # Adversary alters amount in transit from ₹100 to ₹50,000
    payload["amount"] = 50000.00
    
    is_valid, msg, _ = gateway.validate_client_payload(payload)
    print(f"    Gateway Result: Valid={is_valid} | Reason: {msg}")

    # --- Test B: Replay Attack ---
    print("\n--- Test B: Replay Attack (Resending Captured Token) ---")
    valid_payload = client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=200.00)
    gateway.validate_client_payload(valid_payload)  # First valid request
    
    # Replay second request
    is_valid_2, msg_2, _ = gateway.validate_client_payload(valid_payload)
    print(f"    Gateway Result: Valid={is_valid_2} | Reason: {msg_2}")

    # --- Test C: Interbank Quantum Fiber Eavesdropping ---
    print("\n--- Test C: Active Eve Eavesdropper on BB84 Fiber Link ---")
    _, qber, success = qkd.execute_key_exchange(eavesdropper_active=True)
    print(f"    Quantum Channel QBER: {qber*100:.2f}% (Threshold = 11.00%) | Key Established: {success}")


if __name__ == "__main__":
    run_successful_transaction_demo()
    run_attack_simulations_demo()