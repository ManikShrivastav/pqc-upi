# # gateway.py

# import time
# import hashlib
# from typing import Dict, Any, Tuple
# from oqs import Signature
# import config

# class PaymentGateway:
#     def __init__(self, sig_alg: str = config.PQC_SIG_ALG):
#         self.sig_alg = sig_alg
#         self.nonce_cache = set()

#     def validate_client_payload(self, payload: Dict[str, Any]) -> Tuple[bool, str, bool]:
#         """
#         Validates the PQC signature, timestamp, nonce, and context hash.
#         Returns: (is_valid, status_message, requires_pin_fallback)
#         """
#         # 1. Replay Check
#         nonce = payload["nonce"]
#         if nonce in self.nonce_cache:
#             return False, "REPLAY_ATTACK_DETECTED", True

#         # 2. Timestamp Window Check
#         current_time = int(time.time())
#         if abs(current_time - payload["timestamp"]) > config.REPLAY_WINDOW_SECONDS:
#             return False, "TIMESTAMP_EXPIRED", True

#         # 3. Reconstruct and Verify Context Hash
#         expected_context = f"{payload['payee_vpa']}|{payload['amount']:.2f}|{payload['device_hash']}|{payload['timestamp']}|{payload['nonce']}|{payload['geo_location']}"
#         calculated_hash = hashlib.sha256(expected_context.encode()).hexdigest()

#         if calculated_hash != payload["context_hash"]:
#             return False, "PAYLOAD_TAMPERED_HASH_MISMATCH", True

#         # 4. Verify Post-Quantum Signature
#         pub_key = bytes.fromhex(payload["public_key_hex"])
#         signature = bytes.fromhex(payload["signature_hex"])

#         with Signature(self.sig_alg) as verifier:
#             is_valid = verifier.verify(calculated_hash.encode(), signature, pub_key)

#         if not is_valid:
#             return False, "INVALID_PQC_SIGNATURE", True

#         # Cache Nonce to prevent duplicate execution
#         self.nonce_cache.add(nonce)

#         # 5. Evaluate Risk-Based Authentication
#         requires_pin = payload["amount"] > config.FRICTIONLESS_LIMIT
#         return True, "AUTHENTICATION_SUCCESSFUL", requires_pin

# The below code is version 2 of the project. It acts as the experiment. It might work or might not. so for a working model please uncomment
# the above code and comment the below code for version 1.

# gateway.py

import time
import json
import hashlib
from typing import Dict, Any, Tuple
from oqs import Signature, KeyEncapsulation
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import config


class PaymentGateway:
    def __init__(self, sig_alg: str = config.PQC_SIG_ALG, kem_alg: str = config.PQC_KEM_ALG):
        self.sig_alg = sig_alg
        self.kem_alg = kem_alg
        self.nonce_cache = set()

        # Generate Gateway's Ephemeral ML-KEM Keypair for Tier 1 Transport
        with KeyEncapsulation(self.kem_alg) as kem:
            self.kem_public_key = kem.generate_keypair()
            self.kem_private_key = kem.export_secret_key()

    def get_kem_public_key(self) -> bytes:
        return self.kem_public_key

    def decrypt_and_validate_request(
        self, ciphertext_kem: bytes, aes_nonce: bytes, encrypted_payload: bytes
    ) -> Tuple[bool, str, bool, Dict[str, Any]]:
        """
        1. Decapsulates ML-KEM shared transport key.
        2. Decrypts AES-256-GCM payload.
        3. Validates ML-DSA signature, nonces, timestamp, and context hash.
        
        Returns: (is_valid, status_message, requires_pin_fallback, decrypted_payload)
        """
        # --- Step A: ML-KEM Transport Decapsulation ---
        try:
            with KeyEncapsulation(self.kem_alg, secret_key=self.kem_private_key) as kem:
                shared_transport_key = kem.decap_secret(ciphertext_kem)

            aesgcm = AESGCM(shared_transport_key)
            decrypted_bytes = aesgcm.decrypt(aes_nonce, encrypted_payload, None)
            payload = json.loads(decrypted_bytes.decode())
        except Exception as e:
            return False, f"TRANSPORT_DECRYPTION_FAILED: {str(e)}", True, {}

        # --- Step B: Payload Integrity & Signature Validation ---
        is_valid, status_msg, requires_pin = self.validate_client_payload(payload)
        return is_valid, status_msg, requires_pin, payload

    def validate_client_payload(self, payload: Dict[str, Any]) -> Tuple[bool, str, bool]:
        # 1. Replay Check
        nonce = payload["nonce"]
        if nonce in self.nonce_cache:
            return False, "REPLAY_ATTACK_DETECTED", True

        # 2. Timestamp Window Check
        current_time = int(time.time())
        if abs(current_time - payload["timestamp"]) > config.REPLAY_WINDOW_SECONDS:
            return False, "TIMESTAMP_EXPIRED", True

        # 3. Reconstruct and Verify Context Hash
        expected_context = f"{payload['payee_vpa']}|{payload['amount']:.2f}|{payload['device_hash']}|{payload['timestamp']}|{payload['nonce']}|{payload['geo_location']}"
        calculated_hash = hashlib.sha256(expected_context.encode()).hexdigest()

        if calculated_hash != payload["context_hash"]:
            return False, "PAYLOAD_TAMPERED_HASH_MISMATCH", True

        # 4. Verify Post-Quantum Signature
        pub_key = bytes.fromhex(payload["public_key_hex"])
        signature = bytes.fromhex(payload["signature_hex"])

        with Signature(self.sig_alg) as verifier:
            is_valid = verifier.verify(calculated_hash.encode(), signature, pub_key)

        if not is_valid:
            return False, "INVALID_PQC_SIGNATURE", True

        # Cache Nonce
        self.nonce_cache.add(nonce)

        # 5. Risk Rules
        requires_pin = payload["amount"] > config.FRICTIONLESS_LIMIT
        return True, "AUTHENTICATION_SUCCESSFUL", requires_pin