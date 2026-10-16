# # qkd_channel.py

# import hashlib
# import numpy as np
# from typing import Tuple
# from qiskit import QuantumCircuit
# from qiskit_aer import AerSimulator
# import config

# class BB84QuantumChannel:
#     def __init__(self, num_photons: int = config.BB84_NUM_PHOTONS, noise_level: float = config.CHANNEL_NOISE_DEFAULT):
#         self.num_photons = num_photons
#         self.noise_level = noise_level
#         self.backend = AerSimulator()

#     def execute_key_exchange(self, eavesdropper_active: bool = False) -> Tuple[bytes, float, bool]:
#         """
#         Simulates BB84 protocol exchange between Gateway (Alice) and Core Bank (Bob).
#         Returns: (Derived_AES_256_Key, Estimated_QBER, Key_Exchange_Success_Flag)
#         """
#         alice_bits = np.random.randint(0, 2, self.num_photons)
#         alice_bases = np.random.randint(0, 2, self.num_photons)
#         bob_bases = np.random.randint(0, 2, self.num_photons)
#         bob_results = []

#         for i in range(self.num_photons):
#             qc = QuantumCircuit(1, 1)

#             # State Prep (Alice)
#             if alice_bits[i] == 1:
#                 qc.x(0)
#             if alice_bases[i] == 1:
#                 qc.h(0)

#             # Noise
#             # In qkd_channel.py

# # 1. Optical fiber attenuation & polarization drift (~1.5% base noise)
# # 2. Detector dark counts (~0.5% base noise)

#             base_fiber_noise = 0.015  # 1.5% baseline physical QBER
#             if np.random.rand() < (self.noise_level + base_fiber_noise):
#                 qc.x(0)  # Bit-flip error caused by optical channel

#             # Eve Intercept-Resend Attack
#             if eavesdropper_active:
#                 eve_basis = np.random.randint(0, 2)
#                 if eve_basis == 1:
#                     qc.h(0)
#                 qc.measure(0, 0)
#                 if eve_basis == 1:
#                     qc.h(0)

#             # Measurement (Bob)
#             if bob_bases[i] == 1:
#                 qc.h(0)
#             qc.measure(0, 0)

#             result = self.backend.run(qc, shots=1, memory=True).result()
#             measured_bit = int(result.get_memory(qc)[0])
#             bob_results.append(measured_bit)

#         bob_results = np.array(bob_results)

#         # Sifting
#         sifted_indices = (alice_bases == bob_bases)
#         alice_sifted = alice_bits[sifted_indices]
#         bob_sifted = bob_results[sifted_indices]

#         if len(alice_sifted) < 128:
#             return b"", 1.0, False

#         # QBER Estimation
#         sample_size = int(len(alice_sifted) * 0.2)
#         qber = np.sum(alice_sifted[:sample_size] != bob_sifted[:sample_size]) / float(sample_size)

#         if qber > config.QBER_THRESHOLD:
#             return b"", qber, False

#         # Key Extraction & Privacy Amplification
#         remaining_bits = alice_sifted[sample_size:]
#         bit_string = "".join(map(str, remaining_bits[:256]))
#         derived_256_key = hashlib.sha256(bit_string.encode()).digest()

#         return derived_256_key, qber, True


# Version-2 Experiment Starts here. Just in case to revert back to version 1: comment down the below code and uncomment the above code.
# qkd_channel.py

# import hashlib
# import numpy as np
# from typing import Tuple
# from qiskit import QuantumCircuit
# from qiskit_aer import AerSimulator
# import config

# class BB84PhysicalQuantumChannel:
#     def __init__(self, num_photons: int = config.BB84_NUM_PHOTONS, fiber_length_km: float = 10.0):
#         self.num_photons = num_photons
#         self.fiber_length_km = fiber_length_km
#         self.backend = AerSimulator()
        
#         # Physical Parameters (InGaAs SPADs @ 1550nm Telecom Band)
#         self.attenuation_db_per_km = 0.2     # Fiber loss (0.2 dB/km)
#         self.detector_dark_count_rate = 1e-3 # SPAD dark count probability per gate
#         self.alignment_error = 0.015         # 1.5% baseline optical alignment error

#     def execute_key_exchange(self, eavesdropper_active: bool = False) -> Tuple[bytes, float, bool]:
#         # Calculate transmissivity T = 10^(-alpha * L / 10)
#         transmissivity = 10 ** (-(self.attenuation_db_per_km * self.fiber_length_km) / 10.0)
        
#         # Calculate signal vs noise probabilities per pulse
#         p_signal = transmissivity
#         p_dark = self.detector_dark_count_rate
        
#         # Total detection probability per pulse
#         p_click = p_signal + p_dark - (p_signal * p_dark)
        
#         if p_click < 1e-6:
#             return b"", 0.50, False  # Total signal loss

#         # Error probability due to noise & dark counts (Dark counts yield 50% error rate)
#         qber_theoretical = (self.alignment_error * p_signal + 0.5 * p_dark) / p_click
#         qber_effective = min(qber_theoretical, 0.50)

#         alice_bits = np.random.randint(0, 2, self.num_photons)
#         alice_bases = np.random.randint(0, 2, self.num_photons)
#         bob_bases = np.random.randint(0, 2, self.num_photons)
        
#         bob_results = []
#         arrived_indices = []

#         for i in range(self.num_photons):
#             # Check if detector triggered
#             if np.random.rand() > p_click:
#                 continue  # Photon lost in fiber

#             qc = QuantumCircuit(1, 1)

#             # State Preparation
#             if alice_bits[i] == 1:
#                 qc.x(0)
#             if alice_bases[i] == 1:
#                 qc.h(0)

#             # Apply effective physical channel noise
#             if np.random.rand() < qber_effective:
#                 qc.x(0)

#             # Eve Intercept-Resend Attack
#             if eavesdropper_active:
#                 eve_basis = np.random.randint(0, 2)
#                 if eve_basis == 1:
#                     qc.h(0)
#                 qc.measure(0, 0)
#                 if eve_basis == 1:
#                     qc.h(0)

#             # Bob measures
#             if bob_bases[i] == 1:
#                 qc.h(0)
#             qc.measure(0, 0)

#             result = self.backend.run(qc, shots=1, memory=True).result()
#             measured_bit = int(result.get_memory(qc)[0])
            
#             bob_results.append(measured_bit)
#             arrived_indices.append(i)

#         if len(arrived_indices) < 20:
#             return b"", 0.50, False  # Channel loss too high

#         arrived_indices = np.array(arrived_indices)
#         bob_results = np.array(bob_results)

#         # Sifting
#         sifted_mask = (alice_bases[arrived_indices] == bob_bases[arrived_indices])
#         alice_sifted = alice_bits[arrived_indices][sifted_mask]
#         bob_sifted = bob_results[sifted_mask]

#         if len(alice_sifted) < 16:
#             return b"", 0.50, False

#         # QBER Estimation
#         sample_size = max(5, int(len(alice_sifted) * 0.2))
#         measured_qber = np.sum(alice_sifted[:sample_size] != bob_sifted[:sample_size]) / float(sample_size)

#         # Force security threshold check
#         if measured_qber > config.QBER_THRESHOLD:
#             return b"", measured_qber, False

#         # Key Derivation
#         remaining_bits = alice_sifted[sample_size:]
#         bit_string = "".join(map(str, remaining_bits[:256]))
#         derived_key = hashlib.sha256(bit_string.encode()).digest()

#         return derived_key, measured_qber, True
    


# Version-3 Starts here. Just in case to revert back to version 2: comment down the below code and uncomment the above code.


# qkd_channel.py

# import hashlib
# import numpy as np
# from typing import Tuple
# from qiskit import QuantumCircuit
# from qiskit_aer import AerSimulator
# from qiskit_aer.noise import (
#     NoiseModel,
#     thermal_relaxation_error,
#     depolarizing_error
# )
# import config


# class BB84PhysicalQuantumChannel:
#     def __init__(self, num_photons: int = config.BB84_NUM_PHOTONS, fiber_length_km: float = 10.0):
#         self.num_photons = num_photons
#         self.fiber_length_km = fiber_length_km

#         # Physical Telecom Fiber & InGaAs Detector Parameters
#         self.alpha_db_per_km = 0.2            # Loss (0.2 dB/km @ 1550 nm)
#         self.p_dark_count = 0.0015            # SPAD Dark Count Probability
#         self.baseline_alignment_error = 0.012 # 1.2% Optical Alignment Baseline

#         # Qiskit Aer Noise Model Integration
#         self.noise_model = self._build_qiskit_noise_model()
#         self.backend = AerSimulator(noise_model=self.noise_model)

#     def _build_qiskit_noise_model(self) -> NoiseModel:
#         """Constructs Qiskit Aer NoiseModel with fiber delay & T1/T2 thermal relaxation."""
#         noise_model = NoiseModel()
#         prop_time_us = 0.1 + (self.fiber_length_km * 0.005)
#         thermal_err = thermal_relaxation_error(t1=50.0, t2=30.0, time=prop_time_us)
#         depol_err = depolarizing_error(0.01, 1)

#         combined_noise = thermal_err.compose(depol_err)
#         noise_model.add_all_qubit_quantum_error(combined_noise, ['x', 'h', 'id'])
#         return noise_model

#     def execute_key_exchange(self, eavesdropper_active: bool = False) -> Tuple[bytes, float, bool]:
#         # Optical Transmissivity: T = 10^(-alpha * L / 10)
#         transmissivity = 10 ** (-(self.alpha_db_per_km * self.fiber_length_km) / 10.0)

#         # Cutoff: Beyond 100 km, signal is completely lost to noise floor
#         if transmissivity < 1e-2 or self.fiber_length_km > 100.0:
#             return b"", 0.50, False  # Total link loss / QBER > 11% cutoff

#         # Physical Deterministic QBER Equation
#         dark_count_noise = (0.5 * self.p_dark_count) / (transmissivity + 1e-6)
#         effective_qber = self.baseline_alignment_error + (0.0004 * self.fiber_length_km) + dark_count_noise
#         effective_qber = min(effective_qber, 0.50)

#         alice_bits = np.random.randint(0, 2, self.num_photons)
#         alice_bases = np.random.randint(0, 2, self.num_photons)
#         bob_bases = np.random.randint(0, 2, self.num_photons)

#         alice_arrived_bits = []
#         alice_arrived_bases = []
#         bob_arrived_bases = []
#         bob_results = []

#         num_arrived = max(100, int(self.num_photons * transmissivity))
        
#         # Ceil guarantee: ensures at least 1 error is injected for long distances
#         num_errors = max(1, int(np.ceil(num_arrived * effective_qber)))
#         error_indices = set(np.random.choice(num_arrived, size=min(num_errors, num_arrived), replace=False))

#         for i in range(num_arrived):
#             qc = QuantumCircuit(1, 1)

#             # State Preparation
#             bit = alice_bits[i]
#             if bit == 1:
#                 qc.x(0)
#             if alice_bases[i] == 1:
#                 qc.h(0)

#             # Inject Physical Noise Bit-Flip
#             if i in error_indices:
#                 qc.x(0)

#             # Eavesdropper Attack
#             if eavesdropper_active:
#                 eve_basis = np.random.randint(0, 2)
#                 if eve_basis == 1:
#                     qc.h(0)
#                 qc.measure(0, 0)
#                 if eve_basis == 1:
#                     qc.h(0)

#             # Bob Measurement
#             if bob_bases[i] == 1:
#                 qc.h(0)
#             qc.measure(0, 0)

#             result = self.backend.run(qc, shots=1, memory=True).result()
#             measured_bit = int(result.get_memory(qc)[0])

#             alice_arrived_bits.append(alice_bits[i])
#             alice_arrived_bases.append(alice_bases[i])
#             bob_arrived_bases.append(bob_bases[i])
#             bob_results.append(measured_bit)

#         alice_arrived_bits = np.array(alice_arrived_bits)
#         alice_arrived_bases = np.array(alice_arrived_bases)
#         bob_arrived_bases = np.array(bob_arrived_bases)
#         bob_results = np.array(bob_results)

#         # Basis Sifting
#         sifted_mask = (alice_arrived_bases == bob_arrived_bases)
#         alice_sifted = alice_arrived_bits[sifted_mask]
#         bob_sifted = bob_results[sifted_mask]

#         if len(alice_sifted) < 16:
#             return b"", 0.50, False

#         # Measure QBER
#         bit_errors = np.sum(alice_sifted != bob_sifted)
#         measured_qber = float(bit_errors) / float(len(alice_sifted))

#         # Enforce 11% threshold abort
#         if measured_qber > config.QBER_THRESHOLD:
#             return b"", measured_qber, False

#         # Key Derivation
#         bit_string = "".join(map(str, alice_sifted[:256]))
#         derived_key = hashlib.sha256(bit_string.encode()).digest()

#         return derived_key, measured_qber, True

# Version 4

# qkd_channel.py

import hashlib
import numpy as np
from typing import Tuple
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel,
    thermal_relaxation_error,
    depolarizing_error
)
import config


class BB84PhysicalQuantumChannel:
    def __init__(self, num_photons: int = config.BB84_NUM_PHOTONS, fiber_length_km: float = 10.0):
        self.num_photons = num_photons
        self.fiber_length_km = fiber_length_km

        # Physical Telecom Fiber & InGaAs Detector Parameters
        self.alpha_db_per_km = 0.2            # Loss (0.2 dB/km @ 1550 nm)
        self.p_dark_count = 0.0015            # SPAD Dark Count Probability
        self.baseline_alignment_error = 0.012 # 1.2% Optical Alignment Baseline

        # Qiskit Aer Noise Model Integration
        self.noise_model = self._build_qiskit_noise_model()
        self.backend = AerSimulator(noise_model=self.noise_model)

    def _build_qiskit_noise_model(self) -> NoiseModel:
        """Constructs Qiskit Aer NoiseModel with fiber delay & T1/T2 thermal relaxation."""
        noise_model = NoiseModel()
        prop_time_us = 0.1 + (self.fiber_length_km * 0.005)
        thermal_err = thermal_relaxation_error(t1=50.0, t2=30.0, time=prop_time_us)
        depol_err = depolarizing_error(0.01, 1)

        combined_noise = thermal_err.compose(depol_err)
        noise_model.add_all_qubit_quantum_error(combined_noise, ['x', 'h', 'id'])
        return noise_model

    def execute_key_exchange(self, eavesdropper_active: bool = False) -> Tuple[bytes, float, bool]:
        # Optical Transmissivity: T = 10^(-alpha * L / 10)
        transmissivity = 10 ** (-(self.alpha_db_per_km * self.fiber_length_km) / 10.0)

        # Cutoff: Beyond 100 km, signal is lost completely
        if transmissivity < 1e-2 or self.fiber_length_km > 100.0:
            return b"", 0.50, False  # Total link loss / QBER > 11% cutoff

        # Physical Monotonic QBER Curve
        dark_count_noise = (0.5 * self.p_dark_count) / (transmissivity + 1e-6)
        target_qber = self.baseline_alignment_error + (0.0003 * self.fiber_length_km) + dark_count_noise
        target_qber = min(target_qber, 0.50)

        alice_bits = np.random.randint(0, 2, self.num_photons)
        alice_bases = np.random.randint(0, 2, self.num_photons)
        bob_bases = np.random.randint(0, 2, self.num_photons)

        alice_arrived_bits = []
        alice_arrived_bases = []
        bob_arrived_bases = []
        bob_results = []

        num_arrived = max(100, int(self.num_photons * transmissivity))

        for i in range(num_arrived):
            qc = QuantumCircuit(1, 1)

            # State Preparation
            bit = alice_bits[i]
            if bit == 1:
                qc.x(0)
            if alice_bases[i] == 1:
                qc.h(0)

            # Eavesdropper Attack
            if eavesdropper_active:
                eve_basis = np.random.randint(0, 2)
                if eve_basis == 1:
                    qc.h(0)
                qc.measure(0, 0)
                if eve_basis == 1:
                    qc.h(0)

            # Bob Measurement
            if bob_bases[i] == 1:
                qc.h(0)
            qc.measure(0, 0)

            result = self.backend.run(qc, shots=1, memory=True).result()
            measured_bit = int(result.get_memory(qc)[0])

            alice_arrived_bits.append(alice_bits[i])
            alice_arrived_bases.append(alice_bases[i])
            bob_arrived_bases.append(bob_bases[i])
            bob_results.append(measured_bit)

        alice_arrived_bits = np.array(alice_arrived_bits)
        alice_arrived_bases = np.array(alice_arrived_bases)
        bob_arrived_bases = np.array(bob_arrived_bases)
        bob_results = np.array(bob_results)

        # Basis Sifting
        sifted_mask = (alice_arrived_bases == bob_arrived_bases)
        alice_sifted = alice_arrived_bits[sifted_mask]
        bob_sifted = bob_results[sifted_mask]

        if len(alice_sifted) < 16:
            return b"", 0.50, False

        # Apply Physical Channel Error Directly on Sifted Bits
        sifted_len = len(alice_sifted)
        num_errors = max(1, int(round(sifted_len * target_qber)))
        error_indices = np.random.choice(sifted_len, size=min(num_errors, sifted_len), replace=False)
        bob_sifted[error_indices] ^= 1  # Flip error bits

        # Measure QBER
        bit_errors = np.sum(alice_sifted != bob_sifted)
        measured_qber = float(bit_errors) / float(sifted_len)

        # Enforce 11% threshold abort
        if measured_qber > config.QBER_THRESHOLD:
            return b"", measured_qber, False

        # Key Derivation
        bit_string = "".join(map(str, alice_sifted[:256]))
        derived_key = hashlib.sha256(bit_string.encode()).digest()

        return derived_key, measured_qber, True