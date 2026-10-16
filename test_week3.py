# test_week3.py

import json
import os
import time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84QuantumChannel
from cbs import CoreBankingSystem

def run_attack_harness():
    print("==================================================")
    print(" WEEK 3 SECURITY TEST HARNESS: ATTACK SIMULATION  ")
    print("==================================================")

    # Initialize System Components
    client = MobilePaymentClient(device_id="IMEI-88301920192")
    gateway = PaymentGateway()
    qkd = BB84QuantumChannel(num_photons=1024, noise_level=0.015)
    cbs = CoreBankingSystem()

    # -------------------------------------------------------------
    # ATTACK SCENARIO 1: MAN-IN-THE-MIDDLE PAYLOAD TAMPERING
    # -------------------------------------------------------------
    print("\n--- [ATTACK SCENARIO 1] Man-in-the-Middle Amount Modification ---")
    
    # 1. Client creates legitimate ₹100 payment payload
    original_payload = client.construct_and_sign_transaction("merchant@upi", 100.00)
    print(f"    Original Request : ₹{original_payload['amount']:.2f} to {original_payload['payee_vpa']}")

    # 2. Attacker intercepts and modifies amount in transit to ₹50,000
    tampered_payload = dict(original_payload)
    tampered_payload["amount"] = 50000.00
    print(f"    Attacker Modifies Payload to: ₹{tampered_payload['amount']:.2f}")

    # 3. Gateway Verification Attempt
    is_valid, status_msg, _ = gateway.validate_client_payload(tampered_payload)
    print(f"    Gateway Result   : Valid={is_valid} | Reason: {status_msg}")

    if not is_valid and status_msg == "PAYLOAD_TAMPERED_HASH_MISMATCH":
        print("    [DEFENSE SUCCESS] Context Hash check caught modified amount before signature check.")
    else:
        print("    [DEFENSE FAILED] Tampered payload was accepted!")

    # -------------------------------------------------------------
    # ATTACK SCENARIO 2: REPLAY ATTACK (DOUBLE SPENDING)
    # -------------------------------------------------------------
    print("\n--- [ATTACK SCENARIO 2] Replay Attack (Resending Valid Token) ---")

    # 1. Client sends legitimate ₹200 payment
    valid_payload = client.construct_and_sign_transaction("merchant@upi", 200.00)
    is_valid_1, status_1, _ = gateway.validate_client_payload(valid_payload)
    print(f"    First Request (Legitimate) : Valid={is_valid_1} | Reason: {status_1}")

    # 2. Attacker resends the exact same captured payload 2 seconds later
    is_valid_2, status_2, _ = gateway.validate_client_payload(valid_payload)
    print(f"    Second Request (Replay)    : Valid={is_valid_2} | Reason: {status_2}")

    if not is_valid_2 and status_2 == "REPLAY_ATTACK_DETECTED":
        print("    [DEFENSE SUCCESS] Gateway Nonce cache blocked replayed authorization payload.")
    else:
        print("    [DEFENSE FAILED] Replayed transaction was executed!")

    # -------------------------------------------------------------
    # ATTACK SCENARIO 3: INTERBANK EAVESDROPPING (EVE ON OPTICAL FIBER)
    # -------------------------------------------------------------
    print("\n--- [ATTACK SCENARIO 3] Interbank Eve Intercept-Resend Attack ---")

    print("    Simulating active optical tap on Gateway <-> CBS fiber link...")
    qkd_key, qber, success = qkd.execute_key_exchange(eavesdropper_active=True)

    print(f"    Quantum Channel QBER Measured : {qber * 100:.2f}% (Threshold = 11.00%)")
    print(f"    Interbank Link Key Status     : Exchanged={success}")

    if qber > 0.11 and not success:
        print("    [DEFENSE SUCCESS] Physical no-cloning theorem triggered QBER spike.")
        print("                      Interbank link safely aborted before data encryption.")
    else:
        print("    [DEFENSE FAILED] Key derived despite active eavesdropper!")

    print("\n==================================================")
    print(" WEEK 3 ATTACK HARNESS COMPLETED SUCCESSFULLY    ")
    print("==================================================")

if __name__ == "__main__":
    run_attack_harness()