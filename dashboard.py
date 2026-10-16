# dashboard.py

import time
import os
import json
from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84QuantumChannel
from cbs import CoreBankingSystem
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def render_dashboard():
    os.system('clear' if os.name == 'posix' else 'cls')
    print("==========================================================================")
    print("             PQC-UPI QUANTUM-SAFE PAYMENT MONITORING DASHBOARD            ")
    print("==========================================================================")

    client = MobilePaymentClient("IMEI-99201920391")
    gateway = PaymentGateway()
    qkd = BB84QuantumChannel(num_photons=1024)
    cbs = CoreBankingSystem()

    transactions = [
        {"payee": "merchant@upi", "amount": 250.00, "eve": False, "tamper": False},
        {"payee": "store@upi", "amount": 1500.00, "eve": True, "tamper": False},
        {"payee": "vendor@upi", "amount": 4900.00, "eve": False, "tamper": True},
    ]

    for idx, tx in enumerate(transactions, 1):
        print(f"\n[TX #{idx}] Processing payment of ₹{tx['amount']:.2f} to {tx['payee']}...")
        time.sleep(0.5)

        # Build payload
        payload = client.construct_and_sign_transaction(tx['payee'], tx['amount'])
        if tx['tamper']:
            payload['amount'] = 99999.00  # Simulate MitM attack

        # Gateway check
        valid, msg, req_pin = gateway.validate_client_payload(payload)
        print(f" ├─ Tier 1 (PQC Auth)    : Status={msg} | Valid={valid}")

        if not valid:
            print(" └─ Result              : ❌ TRANSACTION BLOCKED BY GATEWAY RISK ENGINE")
            continue

        # QKD check
        key, qber, qkd_ok = qkd.execute_key_exchange(eavesdropper_active=tx['eve'])
        print(f" ├─ Tier 2 (BB84 QKD)   : QBER={qber*100:.2f}% | Key Established={qkd_ok}")

        if not qkd_ok:
            print(" └─ Result              : ❌ TRANSACTION BLOCKED (EAVESDROPPER ON OPTICAL LINK)")
            continue

        # CBS Settlement
        clearing_msg = json.dumps({"payee_vpa": payload["payee_vpa"], "amount": payload["amount"]}).encode()
        aes_nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(aes_nonce, clearing_msg, None)
        settlement = cbs.process_settlement(ciphertext, aes_nonce, key)

        print(f" └─ Result              : ✅ SETTLED SUCCESSFULLY (New Sender Balance: ₹{settlement['sender_balance']:.2f})")

    print("\n==========================================================================")

if __name__ == "__main__":
    render_dashboard()