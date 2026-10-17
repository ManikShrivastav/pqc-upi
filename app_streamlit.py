# app_streamlit.py

import os
import json
import time
import numpy as np
import streamlit as st
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84PhysicalQuantumChannel
from cbs import CoreBankingSystem

st.set_page_config(page_title="PQC-UPI Quantum-Safe Executive Dashboard", page_icon="🛡️", layout="wide")

st.title("🛡️ Quantum-Safe UPI Payment & Interbank QKD Architecture")
st.caption("FIPS 204 ML-DSA-44 Signatures | FIPS 203 ML-KEM-512 Transport | Qiskit BB84 QKD Fiber Channel")

# --- SIDEBAR CONTROL PANEL ---
st.sidebar.header("🎛️ Simulation Parameters")
fiber_length_km = st.sidebar.slider("Optical Fiber Distance (km)", 1.0, 120.0, 15.0, 1.0)
num_photons = st.sidebar.select_slider("BB84 Photons Sent", options=[512, 1024, 2048, 4096], value=2048)
eve_active = st.sidebar.toggle("🚨 Inject Active Eve Eavesdropper", value=False)

st.sidebar.markdown("---")
st.sidebar.subheader("Threat Simulation Controls")
tamper_amount = st.sidebar.checkbox("Tamper Payload Amount (MitM)", value=False)
replay_attack = st.sidebar.checkbox("Replay Captured Nonce Token", value=False)

# Initialize System Core
client = MobilePaymentClient(device_id="IMEI-QUANTUM-SAFE-001")
gateway = PaymentGateway()
qkd = BB84PhysicalQuantumChannel(num_photons=num_photons, fiber_length_km=fiber_length_km)
cbs = CoreBankingSystem()

# --- TABS ---
tab1, tab2 = st.tabs(["💳 Live Transaction Pipeline", "📊 QKD Fiber Channel Analytics"])

with tab1:
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        st.subheader("Client Payment Submission")
        payee_vpa = st.text_input("Payee VPA", "merchant@upi")
        amount = st.number_input("Amount (₹)", min_value=1.0, value=850.0)
        
        if st.button("🚀 Process Payment Request", use_container_width=True):
            t0 = time.time()
            
            # 1. Sign Context Payload
            payload = client.construct_and_sign_transaction(payee_vpa, amount)
            
            if tamper_amount:
                payload["amount"] = 99999.00
                st.warning("⚠️ Attack Injected: Amount altered to ₹99,999.00 in transit.")

            # 2. Encapsulate with ML-KEM
            gw_kem_pk = gateway.get_kem_public_key()
            c_kem, aes_nonce, enc_payload = client.encrypt_payload_with_kem(payload, gw_kem_pk)
            
            if replay_attack:
                # Execute once to populate gateway cache, then execute replay
                gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
                st.warning("⚠️ Attack Injected: Re-submitting identical payload nonce token.")

            # 3. Gateway Validation
            is_valid, msg, req_pin, dec_payload = gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
            t1 = time.time()
            
            if not is_valid:
                st.error(f"❌ Gateway Verification Failed: {msg}")
            else:
                st.success(f"✅ Gateway Verification Passed: {msg}")
                
                # 4. QKD Interbank Link
                qkd_key, qber, qkd_ok = qkd.execute_key_exchange(eavesdropper_active=eve_active)
                st.info(f"🛰️ Interbank BB84 Link: QBER = {qber*100:.2f}% | Status = {'ESTABLISHED' if qkd_ok else 'ABORTED'}")
                
                if not qkd_ok:
                    st.error("🚨 Settlement Terminated: Interbank QBER breached 11.00% safety threshold!")
                else:
                    # 5. CBS Settlement
                    clearing_msg = json.dumps({"payee_vpa": dec_payload["payee_vpa"], "amount": dec_payload["amount"]}).encode()
                    aes_nonce_cbs = os.urandom(12)
                    ciphertext_cbs = AESGCM(qkd_key).encrypt(aes_nonce_cbs, clearing_msg, None)
                    
                    settlement = cbs.process_settlement(ciphertext_cbs, aes_nonce_cbs, qkd_key)
                    st.balloons()
                    st.success(f"💰 Funds Settled Successfully! New Balance: ₹{settlement['sender_balance']:.2f}")

    with col_b:
        st.subheader("Cryptographic Security Trace")
        st.json({
            "Tier 1 Cryptography": {
                "Signature": "FIPS 204 ML-DSA-44",
                "Transport KEM": "FIPS 203 ML-KEM-512",
                "Ingress Nonce Window": "60 Seconds"
            },
            "Tier 2 Physical QKD": {
                "Protocol": "Qiskit BB84 Single-Photon Channel",
                "Distance": f"{fiber_length_km} km",
                "QBER Safety Threshold": "11.00%"
            }
        })

with tab2:
    st.subheader("QBER Performance Curve across Fiber Distances")
    distances = np.linspace(1, 110, 12)
    qbers = []
    
    for d in distances:
        q_channel = BB84PhysicalQuantumChannel(num_photons=1024, fiber_length_km=d)
        _, q, _ = q_channel.execute_key_exchange(eavesdropper_active=eve_active)
        qbers.append(q * 100)
        
    st.line_chart({"Distance (km)": distances, "QBER (%)": qbers}, x="Distance (km)", y="QBER (%)")