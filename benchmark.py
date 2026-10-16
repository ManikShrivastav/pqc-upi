# benchmark.py

import time
import json
import hashlib
import os
import numpy as np
from oqs import Signature
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

def benchmark_pqc_vs_classical(iterations=100):
    print("==================================================")
    print(f" BENCHMARK: ML-DSA-44 vs. ECDSA (secp256r1) [{iterations} runs]")
    print("==================================================")

    # Sample Payload
    payload_str = json.dumps({
        "payee_vpa": "merchant@upi",
        "amount": 500.00,
        "device_id": "IMEI-86420193820194",
        "timestamp": int(time.time()),
        "nonce": os.urandom(16).hex()
    }, sort_keys=True)
    msg_bytes = hashlib.sha256(payload_str.encode()).digest()

    # --- CLASSICAL ECDSA BENCHMARK ---
    print("\n[1] Benchmarking Classical ECDSA (secp256r1)...")
    ecdsa_priv = ec.generate_private_key(ec.SECP256R1())
    ecdsa_pub = ecdsa_priv.public_key()

    ecdsa_sign_times = []
    ecdsa_verify_times = []

    for _ in range(iterations):
        # Sign
        t0 = time.perf_counter()
        sig = ecdsa_priv.sign(msg_bytes, ec.ECDSA(hashes.SHA256()))
        t1 = time.perf_counter()
        ecdsa_sign_times.append((t1 - t0) * 1000)

        # Verify
        t0 = time.perf_counter()
        ecdsa_pub.verify(sig, msg_bytes, ec.ECDSA(hashes.SHA256()))
        t1 = time.perf_counter()
        ecdsa_verify_times.append((t1 - t0) * 1000)

    ecdsa_sig_len = len(sig)

    # --- POST-QUANTUM ML-DSA-44 BENCHMARK ---
    print("[2] Benchmarking Post-Quantum ML-DSA-44...")
    pqc_sig_alg = "ML-DSA-44"
    with Signature(pqc_sig_alg) as signer:
        pqc_pub = signer.generate_keypair()
        pqc_priv = signer.export_secret_key()

    pqc_sign_times = []
    pqc_verify_times = []

    for _ in range(iterations):
        # Sign
        t0 = time.perf_counter()
        with Signature(pqc_sig_alg, secret_key=pqc_priv) as s_inst:
            pqc_sig = s_inst.sign(msg_bytes)
        t1 = time.perf_counter()
        pqc_sign_times.append((t1 - t0) * 1000)

        # Verify
        t0 = time.perf_counter()
        with Signature(pqc_sig_alg) as v_inst:
            v_inst.verify(msg_bytes, pqc_sig, pqc_pub)
        t1 = time.perf_counter()
        pqc_verify_times.append((t1 - t0) * 1000)

    pqc_sig_len = len(pqc_sig)

    # --- DISPLAY METRICS ---
    print("\n==================================================")
    print("               BENCHMARK RESULTS                  ")
    print("==================================================")
    print(f"Metric                       | ECDSA (Classical) | ML-DSA-44 (PQC)")
    print("--------------------------------------------------")
    print(f"Signature Size (Bytes)       | {ecdsa_sig_len:<17} | {pqc_sig_len}")
    print(f"Avg Signing Time (ms)        | {np.mean(ecdsa_sign_times):<17.3f} | {np.mean(pqc_sign_times):.3f}")
    print(f"Avg Verification Time (ms)   | {np.mean(ecdsa_verify_times):<17.3f} | {np.mean(pqc_verify_times):.3f}")
    print("==================================================")

if __name__ == "__main__":
    benchmark_pqc_vs_classical()