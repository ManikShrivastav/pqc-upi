# test_week6_part2_noisemodel.py

from qkd_channel import BB84PhysicalQuantumChannel

def test_qiskit_noise_model():
    print("==========================================================================")
    print(" WEEK 6 PART 2: QISKIT AER NOISEMODEL (T1/T2 & DARK COUNTS) VERIFICATION  ")
    print("==========================================================================")

    distances = [5.0, 20.0, 50.0, 80.0, 110.0]

    for dist in distances:
        qkd = BB84PhysicalQuantumChannel(num_photons=2048, fiber_length_km=dist)
        key, qber, success = qkd.execute_key_exchange(eavesdropper_active=False)
        status = "ESTABLISHED" if success else "ABORTED (QBER HIGH / LOSS)"
        
        print(f" [+] Distance: {dist:5.1f} km | QBER: {qber*100:5.2f}% | Link Status: {status}")

    print("\n==========================================================================")
    print(" SUCCESS: QISKIT NOISEMODEL INTEGRATED & EXECUTED CLEANLY!                ")
    print("==========================================================================")

if __name__ == "__main__":
    test_qiskit_noise_model()