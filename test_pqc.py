# test_pqc.py
import time
import hashlib
import os
import json
from oqs import Signature

def run_pqc_standalone_test():
    print("==================================================")
    print(" TASK 1: STANDALONE POST-QUANTUM SIGNATURE TEST   ")
    print("==================================================")

    sig_alg = "ML-DSA-44"

    # 1. Keypair Generation
    print(f"\n[1] Generating {sig_alg} Keypair for Mobile Client...")
    t0 = time.time()
    with Signature(sig_alg) as signer:
        public_key = signer.generate_keypair()
        private_key = signer.export_secret_key()
    t1 = time.time()
    print(f"    Key Generation Time : {(t1 - t0)*1000:.2f} ms")
    print(f"    Public Key Length   : {len(public_key)} bytes")
    print(f"    Private Key Length  : {len(private_key)} bytes")

    # 2. Construct Context-Bound Payload
    payee_vpa = "merchant@upi"
    amount = 500.00
    device_id = "IMEI-86420193820194"
    timestamp = int(time.time())
    nonce = os.urandom(16).hex()
    geo = "12.9716,77.5946"

    context_str = f"{payee_vpa}|{amount:.2f}|{hashlib.sha256(device_id.encode()).hexdigest()}|{timestamp}|{nonce}|{geo}"
    context_hash = hashlib.sha256(context_str.encode()).hexdigest()

    print(f"\n[2] Assembled Context Vector Hash:")
    print(f"    H(Context) = {context_hash}")

    # 3. Sign Context Hash using ML-DSA Private Key
    t0 = time.time()
    with Signature(sig_alg, secret_key=private_key) as signer_inst:
        signature = signer_inst.sign(context_hash.encode())
    t1 = time.time()
    print(f"\n[3] Signing Context Hash...")
    print(f"    Signing Time        : {(t1 - t0)*1000:.2f} ms")
    print(f"    Signature Size      : {len(signature)} bytes ({len(signature.hex())} hex chars)")

    # 4. Signature Verification
    t0 = time.time()
    with Signature(sig_alg) as verifier:
        is_valid = verifier.verify(context_hash.encode(), signature, public_key)
    t1 = time.time()
    print(f"\n[4] Verifying Signature with Public Key...")
    print(f"    Verification Time   : {(t1 - t0)*1000:.2f} ms")
    print(f"    Is Signature Valid? : {is_valid}")

    assert is_valid, "PQC Signature Verification Failed!"
    print("\n[SUCCESS] Task 1 Completed: ML-DSA-44 engine is fully functional.")

if __name__ == "__main__":
    run_pqc_standalone_test()