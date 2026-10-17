# # test_suite.py

# import os
# import json
# import unittest
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# from client import MobilePaymentClient
# from gateway import PaymentGateway
# from qkd_channel import BB84QuantumChannel
# from cbs import CoreBankingSystem

# class TestPQCUPIArchitecture(unittest.TestCase):

#     def setUp(self):
#         self.client = MobilePaymentClient(device_id="TEST-DEVICE-001")
#         self.gateway = PaymentGateway()
#         self.qkd = BB84QuantumChannel(num_photons=1024, noise_level=0.015)
#         self.cbs = CoreBankingSystem()

#     def test_01_valid_transaction_flow(self):
#         """Test happy path: Valid PQC signature -> Valid BB84 key -> CBS Settlement."""
#         payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=350.00)
#         is_valid, msg, req_pin = self.gateway.validate_client_payload(payload)
        
#         self.assertTrue(is_valid)
#         self.assertEqual(msg, "AUTHENTICATION_SUCCESSFUL")
#         self.assertFalse(req_pin)

#         qkd_key, qber, qkd_success = self.qkd.execute_key_exchange(eavesdropper_active=False)
#         self.assertTrue(qkd_success)
#         self.assertLessEqual(qber, 0.11)

#         # Encrypt & Settle
#         clearing_msg = json.dumps({"payee_vpa": payload["payee_vpa"], "amount": payload["amount"]}).encode()
#         aes_nonce = os.urandom(12)
#         aesgcm = AESGCM(qkd_key)
#         ciphertext = aesgcm.encrypt(aes_nonce, clearing_msg, None)

#         settlement = self.cbs.process_settlement(ciphertext, aes_nonce, qkd_key)
#         self.assertEqual(settlement["status"], "SETTLED_SUCCESS")

#     def test_02_payload_tampering_detection(self):
#         """Test MitM alteration of transaction amount."""
#         payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=100.00)
        
#         # Tamper payload
#         payload["amount"] = 99999.00
#         is_valid, msg, _ = self.gateway.validate_client_payload(payload)
        
#         self.assertFalse(is_valid)
#         self.assertEqual(msg, "PAYLOAD_TAMPERED_HASH_MISMATCH")

#     def test_03_replay_attack_prevention(self):
#         """Test duplicate payload execution within replay window."""
#         payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=500.00)
        
#         # First attempt (Valid)
#         is_valid_1, _, _ = self.gateway.validate_client_payload(payload)
#         self.assertTrue(is_valid_1)

#         # Second attempt (Replay)
#         is_valid_2, msg_2, _ = self.gateway.validate_client_payload(payload)
#         self.assertFalse(is_valid_2)
#         self.assertEqual(msg_2, "REPLAY_ATTACK_DETECTED")

#     def test_04_qkd_eavesdropper_abort(self):
#         """Test BB84 channel termination on active intercept-resend attack."""
#         qkd_key, qber, qkd_success = self.qkd.execute_key_exchange(eavesdropper_active=True)
        
#         self.assertFalse(qkd_success)
#         self.assertGreater(qber, 0.11)
#         self.assertEqual(qkd_key, b"")

# if __name__ == "__main__":
#     unittest.main(verbosity=2)

# The below code is version 2 of the project. It acts as the experiment. It might work or might not. so for a working model please uncomment
# the above code and comment the below code for version 1.

# test_suite.py

import os
import json
import unittest
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from client import MobilePaymentClient
from gateway import PaymentGateway
from qkd_channel import BB84PhysicalQuantumChannel
from cbs import CoreBankingSystem

class TestPQCUPIArchitecture(unittest.TestCase):

    def setUp(self):
        self.client = MobilePaymentClient(device_id="TEST-DEVICE-001")
        self.gateway = PaymentGateway()
        self.qkd = BB84PhysicalQuantumChannel(num_photons=1024, fiber_length_km=10.0)
        self.cbs = CoreBankingSystem()
        self.gw_kem_pk = self.gateway.get_kem_public_key()

    def test_01_valid_transaction_flow(self):
        """Test happy path: ML-KEM transport -> ML-DSA signature -> BB84 key -> CBS Settlement."""
        payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=350.00)
        c_kem, aes_nonce, enc_payload = self.client.encrypt_payload_with_kem(payload, self.gw_kem_pk)

        is_valid, msg, req_pin, dec_payload = self.gateway.decrypt_and_validate_request(
            c_kem, aes_nonce, enc_payload
        )
        
        self.assertTrue(is_valid)
        self.assertEqual(msg, "AUTHENTICATION_SUCCESSFUL")
        self.assertFalse(req_pin)

        qkd_key, qber, qkd_success = self.qkd.execute_key_exchange(eavesdropper_active=False)
        self.assertTrue(qkd_success)
        self.assertLessEqual(qber, 0.11)

        # Encrypt & Settle
        clearing_msg = json.dumps({"payee_vpa": dec_payload["payee_vpa"], "amount": dec_payload["amount"]}).encode()
        aes_nonce_cbs = os.urandom(12)
        aesgcm = AESGCM(qkd_key)
        ciphertext = aesgcm.encrypt(aes_nonce_cbs, clearing_msg, None)

        settlement = self.cbs.process_settlement(ciphertext, aes_nonce_cbs, qkd_key)
        self.assertEqual(settlement["status"], "SETTLED_SUCCESS")

    def test_02_payload_tampering_detection(self):
        """Test MitM alteration of transaction amount."""
        payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=100.00)
        payload["amount"] = 99999.00
        
        c_kem, aes_nonce, enc_payload = self.client.encrypt_payload_with_kem(payload, self.gw_kem_pk)
        is_valid, msg, _, _ = self.gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
        
        self.assertFalse(is_valid)
        self.assertEqual(msg, "PAYLOAD_TAMPERED_HASH_MISMATCH")

    def test_03_replay_attack_prevention(self):
        """Test duplicate payload execution within replay window."""
        payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=500.00)
        c_kem, aes_nonce, enc_payload = self.client.encrypt_payload_with_kem(payload, self.gw_kem_pk)
        
        # First attempt (Valid)
        is_valid_1, _, _, _ = self.gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
        self.assertTrue(is_valid_1)

        # Second attempt (Replay)
        is_valid_2, msg_2, _, _ = self.gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
        self.assertFalse(is_valid_2)
        self.assertEqual(msg_2, "REPLAY_ATTACK_DETECTED")

    def test_04_qkd_eavesdropper_abort(self):
        """Test BB84 channel termination on active intercept-resend attack."""
        qkd_key, qber, qkd_success = self.qkd.execute_key_exchange(eavesdropper_active=True)
        
        self.assertFalse(qkd_success)
        self.assertGreater(qber, 0.11)
        self.assertEqual(qkd_key, b"")

    def test_05_balance_underflow_prevention(self):
        """Test transaction rejection when amount exceeds user balance."""
        payload = self.client.construct_and_sign_transaction(payee_vpa="merchant@upi", amount=999999.00)
        c_kem, aes_nonce, enc_payload = self.client.encrypt_payload_with_kem(payload, self.gw_kem_pk)

        is_valid, _, _, dec_payload = self.gateway.decrypt_and_validate_request(c_kem, aes_nonce, enc_payload)
        self.assertTrue(is_valid)

        qkd_key, _, qkd_success = self.qkd.execute_key_exchange(eavesdropper_active=False)
        self.assertTrue(qkd_success)

        clearing_msg = json.dumps({"payee_vpa": dec_payload["payee_vpa"], "amount": dec_payload["amount"]}).encode()
        aes_nonce_cbs = os.urandom(12)
        ciphertext = AESGCM(qkd_key).encrypt(aes_nonce_cbs, clearing_msg, None)

        settlement = self.cbs.process_settlement(ciphertext, aes_nonce_cbs, qkd_key)
        self.assertEqual(settlement["status"], "REJECTED_INSUFFICIENT_FUNDS")

if __name__ == "__main__":
    unittest.main(verbosity=2)