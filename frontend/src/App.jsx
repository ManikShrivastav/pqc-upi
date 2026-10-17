import React, { useState } from 'react';

export default function App() {
  const [payee, setPayee] = useState('merchant@upi');
  const [amount, setAmount] = useState(500);
  const [fiberLength, setFiberLength] = useState(15);
  const [eveActive, setEveActive] = useState(false);
  const [tamper, setTamper] = useState(false);
  const [replay, setReplay] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handlePayment = async () => {
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch('http://localhost:8000/api/process-payment', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          payee_vpa: payee,
          amount: parseFloat(amount),
          fiber_length_km: parseFloat(fiberLength),
          tamper_payload: tamper,
          simulate_replay: replay,
          eavesdropper_active: eveActive
        })
      });

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setResult({ success: false, message: 'API_CONNECTION_ERROR' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ fontFamily: 'sans-serif', padding: '30px', maxWidth: '900px', margin: '0 auto' }}>
      <h2>🛡️ PQC-UPI Quantum-Safe Banking Portal</h2>
      <p style={{ color: '#666' }}>Enterprise React Dashboard backed by FastAPI & Qiskit Aer Engine</p>
      <hr />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <h3>Transaction Details</h3>
          <label>Payee VPA:</label>
          <input type="text" value={payee} onChange={e => setPayee(e.target.value)} style={{ width: '100%', padding: '8px', marginBottom: '10px' }} />

          <label>Amount (₹):</label>
          <input type="number" value={amount} onChange={e => setAmount(e.target.value)} style={{ width: '100%', padding: '8px', marginBottom: '10px' }} />

          <h3>Physical Fiber Link</h3>
          <label>Distance ({fiberLength} km):</label>
          <input type="range" min="1" max="120" value={fiberLength} onChange={e => setFiberLength(e.target.value)} style={{ width: '100%' }} />

          <h3>Threat Simulations</h3>
          <label><input type="checkbox" checked={eveActive} onChange={e => setEveActive(e.target.checked)} /> Inject Active Eve Eavesdropper</label><br />
          <label><input type="checkbox" checked={tamper} onChange={e => setTamper(e.target.checked)} /> Tamper Amount (MitM Attack)</label><br />
          <label><input type="checkbox" checked={replay} onChange={e => setReplay(e.target.checked)} /> Replay Nonce Token</label><br /><br />

          <button onClick={handlePayment} disabled={loading} style={{ padding: '12px 24px', backgroundColor: '#0066cc', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
            {loading ? 'Executing Quantum Handshake...' : 'Submit Quantum Payment'}
          </button>
        </div>

        <div>
          <h3>Execution Metrics & Audit Trace</h3>
          {result && (
            <div style={{ padding: '15px', backgroundColor: result.success ? '#e6fffa' : '#fff5f5', border: `1px solid ${result.success ? '#38b2ac' : '#feb2b2'}`, borderRadius: '6px' }}>
              <h4>Status: {result.success ? '✅ SUCCESS' : '❌ ABORTED'}</h4>
              <p><strong>Stage:</strong> {result.stage}</p>
              <p><strong>Message:</strong> {result.message}</p>
              {result.qber !== null && <p><strong>Measured QBER:</strong> {result.qber}%</p>}
              {result.settlement && (
                <div>
                  <p><strong>Sender Balance:</strong> ₹{result.settlement.sender_balance}</p>
                  <p><strong>Merchant Balance:</strong> ₹{result.settlement.payee_balance}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}