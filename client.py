# # client.py

# import os
# import time
# import json
# import hashlib
# from typing import Dict, Any
# from oqs import Signature
# import config

# class MobilePaymentClient:
#     def __init__(self, device_id: str, sig_alg: str = config.PQC_SIG_ALG):
#         self.device_id = device_id
#         self.sig_alg = sig_alg
#         self.signer = Signature(self.sig_alg)
#         self.public_key = self.signer.generate_keypair()
#         self.private_key = self.signer.export_secret_key()

#     def get_public_key_hex(self) -> str:
#         return self.public_key.hex()

#     def construct_and_sign_transaction(
#         self, payee_vpa: str, amount: float, geo_location: str = "12.9716,77.5946"
#     ) -> Dict[str, Any]:
#         """Builds a Context-Bound Transaction Payload and signs it with ML-DSA-44."""
#         timestamp = int(time.time())
#         nonce = os.urandom(16).hex()
#         device_hash = hashlib.sha256(self.device_id.encode()).hexdigest()

#         # Canonical Context Vector Assembly
#         context_string = f"{payee_vpa}|{amount:.2f}|{device_hash}|{timestamp}|{nonce}|{geo_location}"
#         context_hash = hashlib.sha256(context_string.encode()).hexdigest()

#         # Generate ML-DSA Signature over Context Hash
#         with Signature(self.sig_alg, secret_key=self.private_key) as signer_inst:
#             signature = signer_inst.sign(context_hash.encode())

#         return {
#             "payee_vpa": payee_vpa,
#             "amount": amount,
#             "timestamp": timestamp,
#             "nonce": nonce,
#             "geo_location": geo_location,
#             "device_hash": device_hash,
#             "context_hash": context_hash,
#             "signature_hex": signature.hex(),
#             "public_key_hex": self.public_key.hex()
#         }

# The below code is version 2 of the project. It acts as the experiment. It might work or might not. so for a working model please uncomment
# the above code and comment the below code for version 1.

# client.py

import os
import time
import json
import hashlib
from typing import Dict, Any, Tuple
from oqs import Signature, KeyEncapsulation
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import config


class MobilePaymentClient:
    def __init__(self, device_id: str, sig_alg: str = config.PQC_SIG_ALG):
        self.device_id = device_id
        self.sig_alg = sig_alg
        self.signer = Signature(self.sig_alg)
        self.public_key = self.signer.generate_keypair()
        self.private_key = self.signer.export_secret_key()

    def get_public_key_hex(self) -> str:
        return self.public_key.hex()

    def construct_and_sign_transaction(
        self, payee_vpa: str, amount: float, geo_location: str = "12.9716,77.5946"
    ) -> Dict[str, Any]:
        """Builds a Context-Bound Transaction Payload and signs it with ML-DSA-44."""
        timestamp = int(time.time())
        nonce = os.urandom(16).hex()
        device_hash = hashlib.sha256(self.device_id.encode()).hexdigest()

        # Canonical Context Vector Assembly
        context_string = f"{payee_vpa}|{amount:.2f}|{device_hash}|{timestamp}|{nonce}|{geo_location}"
        context_hash = hashlib.sha256(context_string.encode()).hexdigest()

        # Generate ML-DSA Signature over Context Hash
        with Signature(self.sig_alg, secret_key=self.private_key) as signer_inst:
            signature = signer_inst.sign(context_hash.encode())

        return {
            "payee_vpa": payee_vpa,
            "amount": amount,
            "timestamp": timestamp,
            "nonce": nonce,
            "geo_location": geo_location,
            "device_hash": device_hash,
            "context_hash": context_hash,
            "signature_hex": signature.hex(),
            "public_key_hex": self.public_key.hex()
        }

    def encrypt_payload_with_kem(
        self, payload: Dict[str, Any], gateway_kem_public_key: bytes
    ) -> Tuple[bytes, bytes, bytes]:
        """
        Uses ML-KEM-512 to establish a quantum-safe shared symmetric transport key,
        then encrypts the JSON payload using AES-256-GCM.
        
        Returns: (ciphertext_kem, aes_nonce, encrypted_payload)
        """
        # 1. ML-KEM Encapsulation
        with KeyEncapsulation(config.PQC_KEM_ALG) as kem:
            ciphertext_kem, shared_transport_key = kem.encap_secret(gateway_kem_public_key)

        # 2. AES-256-GCM Transport Encryption
        aes_nonce = os.urandom(12)
        aesgcm = AESGCM(shared_transport_key)
        serialized_payload = json.dumps(payload).encode()
        encrypted_payload = aesgcm.encrypt(aes_nonce, serialized_payload, None)

        return ciphertext_kem, aes_nonce, encrypted_payload