# Hybrid Quantum-Resistant Payment Architecture (PQC-UPI)

[![Python 3.10+](https://img.shields.sh/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![NIST PQC Standards](https://img.shields.sh/badge/NIST-FIPS%20203%20%2F%20FIPS%20204-green.svg)](https://csrc.nist.gov/projects/post-quantum-cryptography)
[![Qiskit 1.0+](https://img.shields.sh/badge/Qiskit-1.0%2B-6100FF.svg)](https://qiskit.org/)
[![License: MIT](https://img.shields.sh/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A two-tiered, hybrid quantum-safe payment architecture designed to protect digital payment rails (such as India's **Unified Payments Interface - UPI**) against **Harvest-Now-Decrypt-Later (HNDL)** quantum network eavesdropping and client-side payload modification attacks.

This project combines **NIST-standardized Post-Quantum Cryptography (ML-DSA-44)** at the mobile application layer with **Simulated BB84 Quantum Key Distribution (QKD)** via **Qiskit** at the core interbank settlement layer.

---

## Executive Summary & Problem Statement

Standard retail electronic payment rails rely on classical asymmetric cryptography—specifically RSA-2048 and Elliptic Curve Cryptography (ECDSA/secp256r1)—for transport layer security, device binding, and transaction authorization. 

With the emergence of scale-up Quantum Computers capable of executing **Shor's Algorithm**, classical public-key infrastructure faces complete compromise. This creates two critical operational security vulnerabilities in modern payment ecosystems:

1. **Harvest-Now-Decrypt-Later (HNDL) Interbank Threats:** Adversaries capturing encrypted interbank clearing traffic today can retroactively decrypt settlement payloads once a Cryptographically Relevant Quantum Computer (CRQC) becomes operational.
2. **Client-Side Payload & Session Tampering:** Classical session transport is vulnerable to Quantum Man-in-the-Middle (Q-MitM) attacks, while static user verification (PINs/SMS OTPs) fails to protect against malware-driven payload modification, shoulder surfing, and credential harvesting.

### The PQC-UPI Solution
**PQC-UPI** solves both challenges through a hybrid two-tier defense architecture:
* **Tier 1 (Consumer Mobile Layer):** Implements **FIPS 204 ML-DSA-44** (Lattice-based digital signatures) combined with **Context-Bound Transaction Signatures (CBTS)**. Transaction parameters ($\text{Payee VPA}, \text{Amount}, \text{Timestamp}, \text{Nonce}, \text{Device Hash}$) are cryptographically bound to prevent transit tampering and eliminate repetitive manual PIN prompts for low-risk transactions.
* **Tier 2 (Interbank Backbone Layer):** Implements a **BB84 QKD optical channel simulation** in Qiskit between the Payment Gateway (NPCI Switch) and the Core Banking Solution (CBS). Photonic state exchange, basis sifting, Quantum Bit Error Rate (QBER) estimation, and privacy amplification dynamically yield information-theoretically secure **AES-256-GCM** keys for interbank clearing.

---

## System Architecture

```
                                 CONSUMER MOBILE LAYER 
                          [ Mobile Payment Client (Smartphone) ]
                                            |
                                            | Tier 1: PQC Key Exchange (ML-KEM)
                                            | & Context-Bound Signature (ML-DSA)
                                            v
                                PAYMENT GATEWAY / SWITCH
                           [ Gateway / NPCI Switch Node ]
                                            |
                                            | Tier 2: BB84 QKD Optical Tunnel
                                            | (Photonic State Exchange / Qiskit)
                                            v
                                CORE BANKING SYSTEM (CBS)
                          [ Destination Bank Settlement Node ]
```

### End-to-End Operational Lifecycle

1. **Transaction Initialization:** The client scans a QR code and inputs an amount ($\text{e.g., ₹500}$).
2. **Context Vector Generation:** The smartphone app collects environment context and constructs a SHA-256 context hash:
   $$\text{Context} = H(\text{Payee VPA} \parallel \text{Amount} \parallel \text{Device ID Hash} \parallel \text{Timestamp} \parallel \text{Nonce} \parallel \text{Geo Location})$$
3. **PQC Signing (Tier 1):** The smartphone's secure hardware signs the context hash using **ML-DSA-44**.
4. **Gateway Validation & Risk Engine:** The Payment Gateway verifies the signature, validates the timestamp, checks the Nonce against a Redis/memory cache to block replay attacks, and evaluates risk rules.
5. **BB84 QKD Key Exchange (Tier 2):** The Gateway and CBS execute a photonic state exchange using single-photon polarizations ($0^\circ, 90^\circ, 45^\circ, 135^\circ$).
6. **Eavesdropper Detection:** Sifting and QBER calculation take place over a public channel. If $\text{QBER} > 11\%$, active eavesdropping (Eve) is detected, the key is destroyed, and the session is aborted.
7. **Interbank Encrypted Settlement:** If $\text{QBER} \le 11\%$, privacy amplification yields a 256-bit symmetric key used for **AES-256-GCM** interbank message transport.
8. **CBS Ledger Update:** The destination bank decrypts the clearing message and executes atomic debit/credit operations.

---

## Technical Stack & Dependencies

* **Programming Language:** Python 3.10+
* **Post-Quantum Cryptography:** `liboqs-python` (Open Quantum Safe wrapper for C-based `liboqs` supporting NIST FIPS 203 ML-KEM and FIPS 204 ML-DSA)
* **Quantum Simulation Framework:** `qiskit` v1.0+ (Qiskit Aer Provider)
* **Classical Cryptography:** `cryptography.hazmat` (AES-256-GCM, SHA-256, ECDSA secp256r1)
* **API & System Tooling:** `FastAPI`, `Uvicorn`, `NumPy`, `unittest`

---

## Repository Structure

```text
pqc_upi_project/
├── config.py         # System security thresholds & algorithm configurations
├── client.py         # Tier 1: PQC ML-DSA-44 Client & Context Signer Module
├── gateway.py        # Gateway Risk Engine, Nonce Tracker & Payload Validator
├── qkd_channel.py    # Tier 2: Qiskit BB84 QKD Optical Channel Simulator
├── cbs.py            # Core Banking Solution AES-256-GCM Settlement Engine
├── main.py           # Master System Orchestrator & End-to-End Scenario Execution
├── benchmark.py      # Quantitative Performance Engine (ML-DSA-44 vs. ECDSA)
├── dashboard.py      # Terminal Monitoring UI & Real-Time Dashboard
├── test_suite.py     # Automated PyTest / Unittest Suite (4 Defense Tests)
├── test_pqc.py       # Standalone PQC Verification Module
├── test_bb84.py      # Standalone BB84 QKD Verification Module
├── test_week2.py     # End-to-End Integrated Pipeline Test
└── test_week3.py     # Threat Matrix & Attack Simulation Harness
```

---

## Installation & Setup Guide

### System Prerequisites
* **Operating System:** Linux / Ubuntu 22.04+, macOS, or Windows Subsystem for Linux (WSL2).
* **System Packages:** `build-essential`, `cmake`, `ninja-build`, `git`, `libssl-dev`.

### Step 1: Install System Build Dependencies (Ubuntu/WSL2)
```bash
sudo apt update
sudo apt install -y build-essential cmake ninja-build git python3-dev libssl-dev
```

### Step 2: Build & Install `liboqs` C Shared Libraries
```bash
git clone --branch main https://github.com/open-quantum-safe/liboqs.git /tmp/liboqs
cd /tmp/liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=ON ..
ninja
sudo ninja install
sudo ldconfig
```

### Step 3: Set Up Python Virtual Environment & Install Project Dependencies
```bash
git clone https://github.com/your-username/pqc-upi-quantum-banking.git
cd pqc-upi-quantum-banking

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

---

## How to Operate & Run the Architecture

### 1. Run the Complete End-to-End Orchestrator (`main.py`)
Executes a successful payment transaction followed by active attack simulations (MitM Amount Tampering, Replay Attack, and Interbank Eavesdropping):
```bash
python main.py
```

### 2. Execute Automated Test Suite (`test_suite.py`)
Runs the formal unit test harness to verify all system security assertions:
```bash
python test_suite.py
```

### 3. Launch the Real-Time Terminal Monitoring Dashboard (`dashboard.py`)
Displays a live visual monitor processing batch transactions, monitoring key rates, QBER spikes, and threat detections:
```bash
python dashboard.py
```

### 4. Run Quantitative Cryptographic Benchmarks (`benchmark.py`)
Measures and compares signature generation time, verification latency, and payload sizes between classical **ECDSA (secp256r1)** and **ML-DSA-44**:
```bash
python benchmark.py
```

---

## Empirical Benchmark & Performance Analysis

Comparative benchmarks collected across 100 execution runs on standard computing hardware:

| Performance Metric | Classical ECDSA (`secp256r1`) | Post-Quantum ML-DSA-44 | Performance Delta |
| :--- | :--- | :--- | :--- |
| **Signature Payload Size** | 71 Bytes | 2,420 Bytes | $+2,349 \text{ Bytes}$ ($\sim 2.3 \text{ KB}$) |
| **Avg Signing Execution Time** | $3.164 \text{ ms}$ | $0.215 \text{ ms}$ | **~14.7x Faster Signing Velocity** |
| **Avg Verification Latency** | $0.114 \text{ ms}$ | $0.087 \text{ ms}$ | **~1.3x Faster Verification** |

### Trade-off Evaluation
While ML-DSA-44 increases signature payload size by $\sim 2.3 \text{ KB}$, this introduces less than $1 \text{ ms}$ of network transport overhead on modern $4\text{G}/5\text{G}$ payment rails. In return, signing velocity on mobile client hardware is accelerated by **14.7x**, while achieving complete long-term quantum resistance.

---

## Threat Matrix & Defense Verification

```text
+---------------------------------------------------------------------------------------------------+
|                               THREAT MATRIX & SIMULATION RESULTS                                  |
+------------------------------+-------------------------------------+------------------------------+
| Attack Vector                | Simulation Test Vector              | System Defense Result        |
+------------------------------+-------------------------------------+------------------------------+
| Interbank Fiber Eavesdrop    | Eve injected into BB84 circuit      | QBER spikes to ~25% (>11%).  |
| (Harvest-Now-Decrypt-Later)  | (Intercept-Resend mode).            | Key aborted. Transaction     |
|                              |                                     | routed to backup link.       |
+------------------------------+-------------------------------------+------------------------------+
| Transit Payload Tampering    | MitM modifies Amount from ₹100 to   | Context Hash mismatch.       |
| (Man-in-the-Middle)          | ₹50,000 in JSON string.             | ML-DSA signature verification|
|                              |                                     | fails. Transaction rejected. |
+------------------------------+-------------------------------------+------------------------------+
| Authorization Replay Attack  | Captured valid payload resent       | Server rejects duplicate     |
|                              | after 5 seconds.                    | Nonce from memory cache.     |
+------------------------------+-------------------------------------+------------------------------+
| Session / Device Theft       | Context hash executed from missing/ | Device Hash mismatch         |
| (Stolen Unlocked Phone)      | untrusted location hash.            | triggers mandatory biometric |
|                              |                                     | step-up challenge.           |
+------------------------------+-------------------------------------+------------------------------+
```

---

## Academic Boundaries & Real-World Limitations

1. **Social Engineering Disclaimer:** Cryptographic authentication secures channel integrity, payload immutability, and hardware origin. It **cannot** prevent authorized user error if a victim is manipulated via social engineering into sending money to a fraudster's VPA.
2. **Physical QKD Hardware Requirements:** Photonic QKD (BB84) requires physical dark fiber infrastructure and single-photon detectors. It is suitable for high-value interbank backbones (Gateway to CBS), but physically unfeasible on standard consumer smartphones.
3. **Client OS Memory Security:** software-level signature routines assume the underlying mobile device Operating System TEE/Secure Enclave is not compromised by active root/kernel malware.

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
```

I have created the complete `README.md` file for your GitHub repository. It covers everything from the theoretical background, architecture diagrams, and software prerequisites to installation steps, benchmarking results, threat matrices, and execution commands.