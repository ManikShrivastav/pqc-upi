# test_bb84.py
import hashlib
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bb84_standalone_test(num_photons=1024, noise_level=0.01, simulate_eve=False):
    print("==================================================")
    print(" TASK 2: STANDALONE QISKIT BB84 QKD SIMULATION    ")
    print("==================================================")
    print(f" Configuration: Photons={num_photons} | Channel Noise={noise_level*100}% | Eve Active={simulate_eve}")

    backend = AerSimulator()

    # 1. Alice generates random bits and bases (0 = Rectilinear +, 1 = Diagonal x)
    alice_bits = np.random.randint(0, 2, num_photons)
    alice_bases = np.random.randint(0, 2, num_photons)

    # 2. Bob generates random measurement bases
    bob_bases = np.random.randint(0, 2, num_photons)
    bob_results = []

    # 3. Simulate Photonic Transmission Circuit by Circuit
    for i in range(num_photons):
        qc = QuantumCircuit(1, 1)

        # Alice prepares qubit state
        if alice_bits[i] == 1:
            qc.x(0)
        if alice_bases[i] == 1:  # Diagonal basis
            qc.h(0)

        # Channel Noise (Depolarization)
        if np.random.rand() < noise_level:
            qc.x(0)

        # Eve Intercept-Resend Attack Simulation
        if simulate_eve:
            eve_basis = np.random.randint(0, 2)
            if eve_basis == 1:
                qc.h(0)
            qc.measure(0, 0)
            if eve_basis == 1:
                qc.h(0)

        # Bob measures state
        if bob_bases[i] == 1:  # Diagonal basis
            qc.h(0)
        qc.measure(0, 0)

        # Run circuit
        result = backend.run(qc, shots=1, memory=True).result()
        measured_bit = int(result.get_memory(qc)[0])
        bob_results.append(measured_bit)

    bob_results = np.array(bob_results)

    # 4. Sifting Phase
    sifted_mask = (alice_bases == bob_bases)
    alice_sifted = alice_bits[sifted_mask]
    bob_sifted = bob_results[sifted_mask]

    print(f"\n[Sifting] Total Photons Sent : {num_photons}")
    print(f"[Sifting] Sifted Bits Retained: {len(alice_sifted)} (~{len(alice_sifted)/num_photons*100:.1f}%)")

    # 5. QBER Computation (Sample first 20% of sifted bits)
    sample_size = int(len(alice_sifted) * 0.2)
    qber = np.sum(alice_sifted[:sample_size] != bob_sifted[:sample_size]) / float(sample_size)
    print(f"[QBER Estimation] QBER = {qber * 100:.2f}% (Threshold = 11.00%)")

    # 6. Key Derivation & Privacy Amplification
    if qber <= 0.11:
        key_bits = alice_sifted[sample_size:]
        bit_string = "".join(map(str, key_bits[:256]))
        derived_key = hashlib.sha256(bit_string.encode()).digest()
        print(f"[Key Gen] SUCCESS: Derived 256-bit AES Key = {derived_key.hex()[:32]}...")
        return True, qber, derived_key
    else:
        print("[Key Gen] ABORTED: Security threshold breached (Eve or high noise detected).")
        return False, qber, None

if __name__ == "__main__":
    # Test Clean Channel
    print("\n--- TEST RUN A: CLEAN CHANNEL ---")
    run_bb84_standalone_test(noise_level=0.01, simulate_eve=False)

    # Test Eavesdropper Channel
    print("\n--- TEST RUN B: EAVESDROPPER ATTACK ---")
    run_bb84_standalone_test(noise_level=0.01, simulate_eve=True)