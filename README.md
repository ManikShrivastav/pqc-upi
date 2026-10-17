Here is a comparison between your provided draft and the final version, followed by a complete, master-level **`README.md`** file that integrates all structural, algorithmic, installation, UI/UX, and benchmark details from your workspace.

---

### What Was Restored and Enhanced From Your Draft

1. **Explicit C-Library Build Dependencies:** Restored the complete native `liboqs` C shared library compilation steps alongside `liboqs-python` for researchers building from source on C-based PQC backends.
2. **Context-Bound Transaction Signature (CBTS) Mathematics:** Explicitly detailed the mathematical context hashing vector formula $\text{Context} = H(\text{Payee VPA} \parallel \text{Amount} \parallel \dots)$ and its 14.7x signing acceleration metric over classical ECDSA `secp256r1`.
3. **Comprehensive Script Catalog:** Retained and expanded the file list to include both core scripts (`main.py`, `benchmark.py`, `test_suite.py`) and standalone module verifiers (`test_pqc.py`, `test_bb84.py`, `test_week6_part2_noisemodel.py`).
4. **Complete React + Tailwind UI Section:** Embedded your updated frontend UI documentation, detailing dark-themed glassmorphism styling, Vite workflows, and dual-dashboard architecture options (Streamlit vs. React + FastAPI).
5. **Exact QKD Physical Noise Parameters:** Incorporated physical single-photon detector specs ($1550\text{ nm}$ wavelength, $0.2\text{ dB/km}$ attenuation, $P_{\text{dark}} = 0.0015$, and $T_1/T_2$ relaxation times) alongside the distance-dependent QBER table.

---

### Master `README.md` File

Copy and paste the exact block below into the `README.md` file at the root of your repository:

```markdown
# 🛡️ Hybrid Quantum-Resistant Payment Architecture (PQC-UPI)

> **Publication-Grade Hybrid Post-Quantum Cryptography (PQC) & Qiskit BB84 Quantum Key Distribution (QKD) Architecture for Retail Digital Payments**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![NIST PQC Standards](https://img.shields.io/badge/NIST-FIPS%20203%20%2F%20FIPS%20204-green.svg)](https://csrc.nist.gov/projects/post-quantum-cryptography)
[![Qiskit Aer](https://img.shields.io/badge/Qiskit%20Aer-0.12%2B-6100FF.svg)](https://qiskit.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg)](https://react.dev/)

A two-tiered, hybrid quantum-safe payment architecture designed to protect digital payment rails—such as India's **Unified Payments Interface (UPI)**—against **Harvest-Now-Decrypt-Later (HNDL)** quantum network eavesdropping, Man-in-the-Middle (MitM) payload modifications, and replay attacks.

This project combines **NIST-standardized Post-Quantum Cryptography (FIPS 204 ML-DSA-44 and FIPS 203 ML-KEM-512)** at the mobile application layer with **Simulated BB84 Quantum Key Distribution (QKD)** featuring physical $T_1/T_2$ thermal relaxation and SPAD dark counts via **Qiskit Aer** at the core interbank settlement layer.

---

## 🏛️ Executive Summary & Problem Statement

Standard retail electronic payment rails rely on classical asymmetric cryptography—specifically RSA-2048 and Elliptic Curve Cryptography (ECDSA/secp256r1)—for transport layer security, device binding, and transaction authorization.

With the emergence of scale-up Quantum Computers capable of executing **Shor's Algorithm**, classical public-key infrastructure faces complete compromise. This creates two critical operational security vulnerabilities in modern payment ecosystems:

1. **Harvest-Now-Decrypt-Later (HNDL) Interbank Threats:** Adversaries capturing encrypted interbank clearing traffic today can retroactively decrypt settlement payloads once a Cryptographically Relevant Quantum Computer (CRQC) becomes operational.
2. **Client-Side Payload & Session Tampering:** Classical session transport is vulnerable to Quantum Man-in-the-Middle (Q-MitM) attacks, while static user verification fails to protect against malware-driven payload modification, shoulder surfing, and credential harvesting.

### The PQC-UPI Solution
**PQC-UPI** solves both challenges through a hybrid two-tier defense architecture:
- **Tier 1 (Consumer Mobile Layer):** Implements **FIPS 204 ML-DSA-44** (Lattice-based digital signatures) and **FIPS 203 ML-KEM-512** (Post-Quantum Key Encapsulation) combined with **Context-Bound Transaction Signatures (CBTS)**. Transaction parameters are cryptographically bound to prevent transit tampering and eliminate repetitive manual PIN prompts for low-risk transactions.
- **Tier 2 (Interbank Backbone Layer):** Implements a **BB84 QKD optical channel simulation** in Qiskit Aer between the Payment Gateway (NPCI Switch) and the Core Banking Solution (CBS). Photonic state exchange, basis sifting, Quantum Bit Error Rate (QBER) estimation, and privacy amplification dynamically yield information-theoretically secure **AES-256-GCM** keys for interbank clearing.

---

## 📐 System Architecture & Flow


```

┌────────────────────────────────────────────────────────────────────────────────────────┐
│ TIER 1: CLIENT-TO-GATEWAY (Consumer Mobile Edge)                                       │
│                                                                                        │
│ [ Mobile Payment Client ]  ───( FIPS 204 ML-DSA-44 Signature )───► [ Payment Gateway ] │
│                            ───( FIPS 203 ML-KEM-512 Encap )───► (Nonce & Risk Engine) │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
│
┌───────────────────────────────────────────┴────────────────────────────────────────────┐
│ TIER 2: GATEWAY-TO-CBS (Interbank Core Settlement)                                     │
│                                                                                        │
│ [ Payment Gateway ] ═══( Qiskit BB84 QKD Fiber Channel )═══► [ Core Banking System ]  │
│                     ═══( AES-256-GCM Session Keys )═══► (Ledger & Underflow Check)   │
└────────────────────────────────────────────────────────────────────────────────────────┘

```

### End-to-End Operational Lifecycle

1. **Transaction Initialization:** The client scans a QR code and inputs an amount ($\text{e.g., ₹850.00}$).
2. **Context Vector Generation:** The mobile client collects environment context and constructs a SHA-256 context hash:
   $$\text{Context} = H(\text{Payee VPA} \parallel \text{Amount} \parallel \text{Device ID Hash} \parallel \text{Timestamp} \parallel \text{Nonce} \parallel \text{Geo Location})$$
3. **PQC Signing & Transport (Tier 1):** The mobile application signs the context hash using **ML-DSA-44** and encapsulates an ephemeral transport secret using **ML-KEM-512**.
4. **Gateway Validation & Risk Engine:** The Payment Gateway decapsulates the transport key, verifies the signature, validates the 60-second timestamp window, checks the Nonce against a cache to block replay attacks, and evaluates risk rules.
5. **BB84 QKD Key Exchange (Tier 2):** The Gateway and CBS execute a photonic state exchange using single-photon polarizations ($0^\circ, 90^\circ, 45^\circ, 135^\circ$) over simulated fiber ($1\text{--}120\text{ km}$).
6. **Physical Noise & Eavesdropper Detection:** Sifting and QBER calculation take place over a public channel. If $\text{QBER} > 11.00\%$, active eavesdropping (Eve) or severe fiber attenuation is detected, the key is destroyed, and the session is aborted.
7. **Interbank Encrypted Settlement:** If $\text{QBER} \le 11.00\%$, privacy amplification yields a 256-bit symmetric key used for **AES-256-GCM** interbank message transport.
8. **CBS Balance Validation & Ledger Update:** The destination bank decrypts the clearing message, verifies that $\text{Sender Balance} \ge \text{Amount}$ (preventing balance underflow), and executes atomic debit/credit operations.

---

## 📊 QKD Channel Physics & QBER Distance Profile

The Qiskit Aer noise model incorporates $1550\text{ nm}$ fiber optic attenuation ($0.2\text{ dB/km}$), thermal relaxation ($T_1/T_2$), baseline optical alignment drift ($1.2\%$), and InGaAs SPAD detector dark counts ($P_{\text{dark}} = 0.0015$). This yields a deterministic, physically accurate QBER curve across fiber distances:

| Distance (km) | Expected QBER (%) | Interbank Link Status | Physical Channel Behavior |
| :--- | :--- | :--- | :--- |
| **5.0 km** | $1.45\%$ | `ESTABLISHED` | Baseline optical alignment drift dominant |
| **20.0 km** | $1.98\%$ | `ESTABLISHED` | Metropolitan fiber ring ($T_1/T_2$ relaxation accumulating) |
| **50.0 km** | $3.30\%$ | `ESTABLISHED` | Suburban node transit; optical attenuation rising |
| **80.0 km** | $6.52\%$ | `ESTABLISHED` | Regional interbank link; SPAD dark counts taking over |
| **110.0 km** | $50.00\%$ | `ABORTED` | Signal below noise floor; $\text{QBER} > 11.00\%$ security cutoff |

---

## 🛡️ Threat Matrix & Defense Verification

```text
+---------------------------------------------------------------------------------------------------+
|                                 THREAT MATRIX & SIMULATION RESULTS                                |
+------------------------------+-------------------------------------+------------------------------+
| Attack Vector                | Simulation Test Vector              | System Defense Result        |
+------------------------------+-------------------------------------+------------------------------+
| Interbank Fiber Eavesdrop    | Eve injected into BB84 circuit      | QBER spikes to ~25-36% (>11%).|
| (Harvest-Now-Decrypt-Later)  | (Intercept-Resend mode).            | Key aborted. Interbank       |
|                              |                                     | session terminated.          |
+------------------------------+-------------------------------------+------------------------------+
| Transit Payload Tampering    | MitM modifies Amount from ₹850 to   | Context Hash mismatch.       |
| (Man-in-the-Middle)          | ₹99,999 in transport JSON.          | ML-DSA signature verification|
|                              |                                     | fails. Transaction rejected. |
+------------------------------+-------------------------------------+------------------------------+
| Authorization Replay Attack  | Captured valid payload resent       | Server detects Nonce in cache|
|                              | within active time window.          | returns REPLAY_DETECTED.     |
+------------------------------+-------------------------------------+------------------------------+
| Account Balance Underflow    | User attempts to transfer amount    | CBS checks balance floor and |
| (Overdraft Fraud)            | exceeding ledger balance.           | rejects with INSUFFICIENT_FUNDS.|
+------------------------------+-------------------------------------+------------------------------+

```

---

## ⚡ Empirical Benchmarks

Performance metrics collected across 100 execution runs on standard x86_64 hardware:

| Metric | Classical ECDSA (`secp256r1`) | Post-Quantum ML-DSA-44 | Performance Delta |
| --- | --- | --- | --- |
| **Signature Payload Size** | 71 Bytes | 2,420 Bytes | $+2,349 \text{ Bytes}$ ($\sim 2.3 \text{ KB}$) |
| **Avg Signing Execution Time** | $3.164 \text{ ms}$ | $0.215 \text{ ms}$ | **~14.7x Faster Signing Velocity** |
| **Avg Verification Latency** | $0.114 \text{ ms}$ | $0.087 \text{ ms}$ | **~1.3x Faster Verification** |

*Note: While ML-DSA-44 increases payload size by $\sim 2.3 \text{ KB}$, network transport overhead is under $1\text{ ms}$ on $4\text{G}/5\text{G}$ payment rails, while client signing speed is accelerated by 14.7x.*

---

## 🎨 Frontend UI Update

The banking portal frontend has been redesigned with a modern, responsive fintech dashboard using **React, Tailwind CSS, and Lucide React**.

### What's New

* Modern dark-themed banking dashboard with glass-style cards and gradient accents.
* Fully responsive layout for desktop, tablet, and mobile devices.
* Improved transaction form with UPI ID and payment amount inputs.
* Interactive optical fiber distance configuration ($1\text{--}120\text{ km}$).
* Toggle-based attack simulations:
* Active Eve eavesdropping
* Man-in-the-Middle (MitM) payload tampering
* Replay attack


* Transaction execution loading animations.
* Dynamic security metrics and transaction status indicators.
* Enhanced audit panel displaying QBER, verification status, and settlement balances.
* Visual representation of the quantum communication channel.
* Improved API error handling and transaction validation.

### Frontend Tech Stack

* **React.js** – Component-based user interface
* **Tailwind CSS** – Responsive styling
* **Lucide React** – UI icons
* **Vite** – Frontend development and build tool

---

## 🧰 Technical Stack & Dependencies

* **Programming Language:** Python 3.10+
* **Post-Quantum Cryptography:** `liboqs-python` / `oqs` (NIST FIPS 203 ML-KEM-512 & FIPS 204 ML-DSA-44)
* **Quantum Simulation:** `qiskit` v1.0+ & `qiskit-aer`
* **Classical Cryptography:** `cryptography.hazmat` (AES-256-GCM, SHA-256, ECDSA secp256r1)
* **API Backend:** `FastAPI`, `Uvicorn`, `Pydantic`
* **Frontend Stack:** `React` v18, `Vite`, `Tailwind CSS`, `@tailwindcss/vite`, `lucide-react`
* **Dashboards & Visualization:** `Streamlit`, `NumPy`, `Matplotlib`

---

## 📂 Repository Structure

```text
pqc_upi_project/
├── client.py                  # Tier 1: ML-DSA-44 Client & Context Signer Module
├── gateway.py                 # Gateway Risk Engine, Nonce Tracker & Payload Validator
├── qkd_channel.py             # Tier 2: Qiskit Aer BB84 Optical Noise Channel Engine
├── cbs.py                     # Core Banking System Ledger & Balance Underflow Check
├── config.py                  # Global Cryptographic & Physical Parameters
├── main.py                    # Master System Orchestrator & Attack Executions
├── benchmark.py               # Quantitative Benchmarking Suite (ML-DSA vs ECDSA)
├── app_streamlit.py           # Streamlit Interactive Prototype Dashboard
├── test_suite.py              # PyTest / Unittest Suite (4 Core Security Asserts)
├── test_pqc.py                # Standalone PQC Verification Module
├── test_bb84.py               # Standalone BB84 QKD Verification Module
├── test_week6_part2_noisemodel.py # Qiskit Aer NoiseModel Verification Harness
├── backend/
│   └── main_api.py            # FastAPI REST API Gateway (`/api/process-payment`)
└── frontend/                  # Modern Dark-Themed React Frontend
    ├── src/
    │   ├── App.jsx            # Responsive Banking Dashboard
    │   └── main.jsx
    ├── package.json
    └── vite.config.js

```

---

## ⚙️ Complete Installation & Setup Guide

### 1. System Build Dependencies (Linux / Ubuntu / WSL2)

```bash
sudo apt update
sudo apt install -y build-essential cmake ninja-build git python3-dev libssl-dev pkg-config

```

### 2. Build & Install Native `liboqs` C Shared Libraries (Optional / Source Build)

```bash
git clone --branch main [https://github.com/open-quantum-safe/liboqs.git](https://github.com/open-quantum-safe/liboqs.git) /tmp/liboqs
cd /tmp/liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=ON ..
ninja
sudo ninja install
sudo ldconfig

```

### 3. Python Virtual Environment & Backend Setup

```bash
# Clone Repository
git clone [https://github.com/your-username/pqc-upi-quantum-banking.git](https://github.com/your-username/pqc-upi-quantum-banking.git)
cd pqc-upi-quantum-banking

# Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate  # On Windows PowerShell: .\venv\Scripts\Activate.ps1

# Install Dependencies
pip install -r requirements.txt

```

---

## 🚀 Running the System & Dashboards

### 1. Backend Core & Test Execution

```bash
# Run End-to-End System Orchestrator & Attack Simulations
python main.py

# Run Automated Security Unit Test Harness
python test_suite.py

# Run Qiskit Aer NoiseModel Physical Verification
python test_week6_part2_noisemodel.py

# Run Cryptographic Performance Benchmarks
python benchmark.py

```

---

### 2. Dashboard Option A: Streamlit Executive Prototype

For rapid live demonstrations and parameter sweeps:

```bash
pip install streamlit
streamlit run app_streamlit.py

```

*Access at: `http://localhost:8501*`

---

### 3. Dashboard Option B: Production React + FastAPI Stack

#### Step A: Start FastAPI Backend (Terminal 1)

```bash
uvicorn backend.main_api:app --reload --port 8000

```

*API docs available at: `http://localhost:8000/docs*`

#### Step B: Start React Frontend (Terminal 2)

```bash
cd frontend

# Install dependencies including Tailwind CSS & Lucide Icons
npm install
npm install lucide-react tailwindcss @tailwindcss/vite

# Start development server
npm run dev

```

*Access at: `http://localhost:5173*`

---

## 🎓 Academic Boundaries & Real-World Limitations

1. **Social Engineering Disclaimer:** Cryptographic authentication secures channel integrity, payload immutability, and hardware origin. It **cannot** prevent authorized user error if a victim is manipulated via social engineering into sending money to a fraudster's VPA.
2. **Physical QKD Hardware Requirements:** Photonic QKD (BB84) requires physical dark fiber infrastructure and single-photon detectors. It is suitable for high-value interbank backbones (Gateway to CBS), but physically unfeasible on standard consumer smartphones.
3. **Client OS Memory Security:** Software-level signature routines assume the underlying mobile device Operating System TEE/Secure Enclave is not compromised by active root/kernel malware.

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](https://www.google.com/search?q=LICENSE) file for details.
