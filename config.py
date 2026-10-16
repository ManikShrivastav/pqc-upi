# config.py

# Tier 1: Post-Quantum Cryptography Settings (NIST Standards)
PQC_SIG_ALG = "ML-DSA-44"      # FIPS 204 Digital Signature Algorithm
PQC_KEM_ALG = "ML-KEM-512"     # FIPS 203 Key Encapsulation Mechanism

# Tier 2: Interbank QKD Settings
BB84_NUM_PHOTONS = 1024        # Number of single-photon pulses per QKD run
QBER_THRESHOLD = 0.11          # 11% error rate maximum cutoff for secure keys
CHANNEL_NOISE_DEFAULT = 0.01   # 1% baseline optical fiber noise

# Transaction & Security Limits
REPLAY_WINDOW_SECONDS = 30     # Max age of timestamp to prevent replay
FRICTIONLESS_LIMIT = 2000.00   # Max amount for automatic (PIN-less) authorization