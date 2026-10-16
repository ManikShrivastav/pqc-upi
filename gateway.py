# gateway.py

import time
import hashlib
from typing import Dict, Any, Tuple
from oqs import Signature
import config

class PaymentGateway:
    def __init__(self, sig_alg: str = config.PQC_SIG_ALG):
        self.sig_alg = sig_alg
        self.nonce_cache = set()

    def validate_client_payload(self, payload: Dict[str, Any]) -> Tuple[bool, str, bool]:
        """
        Validates the PQC signature, timestamp, nonce, and context hash.
        Returns: (is_valid, status_message, requires_pin_fallback)
        """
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

        # Cache Nonce to prevent duplicate execution
        self.nonce_cache.add(nonce)

        # 5. Evaluate Risk-Based Authentication
        requires_pin = payload["amount"] > config.FRICTIONLESS_LIMIT
        return True, "AUTHENTICATION_SUCCESSFUL", requires_pin