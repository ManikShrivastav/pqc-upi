# cbs.py

import json
from typing import Dict, Any
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class CoreBankingSystem:
    def __init__(self):
        self.ledgers = {
            "user@upi": 10000.00,
            "merchant@upi": 2500.00
        }

    def process_settlement(
        self, encrypted_payload: bytes, aes_nonce: bytes, qkd_key: bytes, sender_vpa: str = "user@upi"
    ) -> Dict[str, Any]:
        """Decrypts interbank clearing message using BB84 key and updates ledgers."""
        try:
            aesgcm = AESGCM(qkd_key)
            decrypted_bytes = aesgcm.decrypt(aes_nonce, encrypted_payload, None)
            tx_data = json.loads(decrypted_bytes.decode())

            payee_vpa = tx_data["payee_vpa"]
            amount = tx_data["amount"]

            if self.ledgers.get(sender_vpa, 0) >= amount:
                self.ledgers[sender_vpa] -= amount
                self.ledgers[payee_vpa] = self.ledgers.get(payee_vpa, 0) + amount
                return {
                    "status": "SETTLED_SUCCESS",
                    "sender_balance": self.ledgers[sender_vpa],
                    "payee_balance": self.ledgers[payee_vpa],
                    "settled_amount": amount
                }
            else:
                return {"status": "FAILED_INSUFFICIENT_FUNDS"}

        except Exception as e:
            return {"status": "DECRYPTION_OR_INTEGRITY_FAILURE", "error": str(e)}