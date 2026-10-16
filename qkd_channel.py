# qkd_channel.py

import hashlib
import numpy as np
from typing import Tuple
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import config

class BB84QuantumChannel:
    def __init__(self, num_photons: int = config.BB84_NUM_PHOTONS, noise_level: float = config.CHANNEL_NOISE_DEFAULT):
        self.num_photons = num_photons
        self.noise_level = noise_level
        self.backend = AerSimulator()

    def execute_key_exchange(self, eavesdropper_active: bool = False) -> Tuple[bytes, float, bool]:
        """
        Simulates BB84 protocol exchange between Gateway (Alice) and Core Bank (Bob).
        Returns: (Derived_AES_256_Key, Estimated_QBER, Key_Exchange_Success_Flag)
        """
        alice_bits = np.random.randint(0, 2, self.num_photons)
        alice_bases = np.random.randint(0, 2, self.num_photons)
        bob_bases = np.random.randint(0, 2, self.num_photons)
        bob_results = []

        for i in range(self.num_photons):
            qc = QuantumCircuit(1, 1)

            # State Prep (Alice)
            if alice_bits[i] == 1:
                qc.x(0)
            if alice_bases[i] == 1:
                qc.h(0)

            # Noise
            # In qkd_channel.py

# 1. Optical fiber attenuation & polarization drift (~1.5% base noise)
# 2. Detector dark counts (~0.5% base noise)

            base_fiber_noise = 0.015  # 1.5% baseline physical QBER
            if np.random.rand() < (self.noise_level + base_fiber_noise):
                qc.x(0)  # Bit-flip error caused by optical channel

            # Eve Intercept-Resend Attack
            if eavesdropper_active:
                eve_basis = np.random.randint(0, 2)
                if eve_basis == 1:
                    qc.h(0)
                qc.measure(0, 0)
                if eve_basis == 1:
                    qc.h(0)

            # Measurement (Bob)
            if bob_bases[i] == 1:
                qc.h(0)
            qc.measure(0, 0)

            result = self.backend.run(qc, shots=1, memory=True).result()
            measured_bit = int(result.get_memory(qc)[0])
            bob_results.append(measured_bit)

        bob_results = np.array(bob_results)

        # Sifting
        sifted_indices = (alice_bases == bob_bases)
        alice_sifted = alice_bits[sifted_indices]
        bob_sifted = bob_results[sifted_indices]

        if len(alice_sifted) < 128:
            return b"", 1.0, False

        # QBER Estimation
        sample_size = int(len(alice_sifted) * 0.2)
        qber = np.sum(alice_sifted[:sample_size] != bob_sifted[:sample_size]) / float(sample_size)

        if qber > config.QBER_THRESHOLD:
            return b"", qber, False

        # Key Extraction & Privacy Amplification
        remaining_bits = alice_sifted[sample_size:]
        bit_string = "".join(map(str, remaining_bits[:256]))
        derived_256_key = hashlib.sha256(bit_string.encode()).digest()

        return derived_256_key, qber, True