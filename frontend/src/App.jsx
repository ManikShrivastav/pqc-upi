
import React, { useState } from "react";
import {
  ShieldCheck, ShieldAlert, Activity, ArrowUpRight,
  ArrowRight, Zap, LockKeyhole, Radio, Network,
  CreditCard, CheckCircle2, XCircle, AlertTriangle,
  RefreshCw, Terminal, Eye, Fingerprint, Copy,
  Check, Menu, X, Server, Wifi, ChevronRight,
  IndianRupee, Clock3, Cpu
} from "lucide-react";

const API_URL = "http://localhost:8000/api/process-payment";

const money = (value) => {
  const n = Number(value);
  return Number.isFinite(n)
    ? n.toLocaleString("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2,
      })
    : "—";
};

function Card({ children, className = "" }) {
  return (
    <section className={`rounded-2xl border border-slate-800/90 bg-[#101b2d]/90 p-5 sm:p-6 shadow-xl shadow-black/10 ${className}`}>
      {children}
    </section>
  );
}

function SectionTitle({ icon: Icon, title, subtitle }) {
  return (
    <div className="flex items-start gap-3 mb-6">
      <div className="p-2.5 rounded-xl bg-cyan-400/10 text-cyan-400">
        <Icon size={19} />
      </div>
      <div>
        <h2 className="text-base sm:text-lg font-semibold text-white">
          {title}
        </h2>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          {subtitle}
        </p>
      </div>
    </div>
  );
}

function Toggle({ checked, onChange }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className={`relative w-11 h-6 shrink-0 rounded-full transition-colors duration-200 ${
        checked ? "bg-cyan-500" : "bg-slate-700"
      }`}
    >
      <span
        className={`absolute top-1 left-1 h-4 w-4 rounded-full bg-white shadow transition-transform duration-200 ${
          checked ? "translate-x-5" : ""
        }`}
      />
    </button>
  );
}

function ThreatRow({ icon: Icon, title, description, checked, onChange }) {
  return (
    <div className={`flex items-center justify-between gap-3 p-4 rounded-xl border transition-all ${
      checked
        ? "border-amber-500/40 bg-amber-500/5"
        : "border-slate-800 bg-[#0a1425]"
    }`}>
      <div className="flex items-start gap-3 min-w-0">
        <div className={`p-2 rounded-lg ${
          checked ? "text-amber-400 bg-amber-500/10" : "text-slate-400 bg-slate-800/70"
        }`}>
          <Icon size={18} />
        </div>
        <div>
          <p className="font-medium text-sm text-slate-100">{title}</p>
          <p className="text-xs text-slate-400 mt-1 leading-relaxed">
            {description}
          </p>
        </div>
      </div>
      <Toggle checked={checked} onChange={onChange} />
    </div>
  );
}

function Metric({ icon: Icon, label, value, subtitle, accent = "cyan" }) {
  const color = {
    cyan: "text-cyan-400 bg-cyan-400/10",
    violet: "text-violet-400 bg-violet-400/10",
    emerald: "text-emerald-400 bg-emerald-400/10",
    amber: "text-amber-400 bg-amber-400/10",
  }[accent];

  return (
    <div className="rounded-2xl border border-slate-800 bg-[#101b2d] p-4 sm:p-5">
      <div className="flex justify-between items-start gap-2">
        <p className="text-xs text-slate-400">{label}</p>
        <span className={`p-2 rounded-lg ${color}`}>
          <Icon size={17} />
        </span>
      </div>
      <p className="text-xl sm:text-2xl font-bold text-white mt-3 break-words">
        {value}
      </p>
      <p className="text-xs text-slate-500 mt-2">{subtitle}</p>
    </div>
  );
}

function AuditRow({ label, value }) {
  return (
    <div className="flex items-start justify-between gap-4 py-3 border-b border-slate-800/80 last:border-0">
      <span className="text-xs sm:text-sm text-slate-400">{label}</span>
      <span className="text-xs sm:text-sm text-slate-100 font-medium text-right break-all">
        {value ?? "—"}
      </span>
    </div>
  );
}

function AuditPanel({ result, loading, error, onReset }) {
  return (
    <Card className="h-full">
      <div className="flex justify-between items-center gap-2 mb-6">
        <div>
          <h2 className="font-semibold text-lg">Execution Audit</h2>
          <p className="text-xs text-slate-400 mt-1">
            Transaction verification and results
          </p>
        </div>
        <span className="text-[10px] tracking-wider text-cyan-300 border border-cyan-500/20 bg-cyan-500/10 px-2.5 py-1.5 rounded-full">
          AUDIT TRACE
        </span>
      </div>

      {loading ? (
        <div role="status" className="py-14 flex flex-col items-center text-center animate-fade-up">
          <div className="relative mb-7">
            <div className="h-20 w-20 rounded-full border-4 border-slate-800 border-t-cyan-400 animate-spin" />
            <LockKeyhole size={27} className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 text-cyan-400" />
          </div>
          <h3 className="text-lg font-semibold">Processing transaction</h3>
          <p className="text-sm text-slate-400 mt-3 max-w-xs">
            Waiting for quantum handshake and backend security verification...
          </p>
          <div className="flex items-center gap-2 mt-6 text-xs text-cyan-400">
            <span className="h-2 w-2 rounded-full bg-cyan-400 animate-pulse" />
            FastAPI request in progress
          </div>
        </div>
      ) : error ? (
        <div className="animate-fade-up">
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-5">
            <XCircle size={29} className="text-rose-400 mb-3" />
            <h3 className="font-semibold text-rose-300">
              Connection failed
            </h3>
            <p className="text-sm text-slate-300 mt-2 break-words">
              {error}
            </p>
          </div>
          <p className="text-xs text-slate-400 mt-4 leading-relaxed">
            Check that FastAPI is running on port 8000 and CORS allows your React origin.
          </p>
          <button onClick={onReset} className="mt-5 flex items-center gap-2 text-sm text-cyan-400 hover:text-cyan-300">
            <RefreshCw size={15} /> Clear results
          </button>
        </div>
      ) : result ? (
        <div className="animate-fade-up">
          <div className={`rounded-xl border p-5 mb-5 ${
            result.success
              ? "border-emerald-500/30 bg-emerald-500/10"
              : "border-rose-500/30 bg-rose-500/10"
          }`}>
            {result.success ? (
              <CheckCircle2 size={30} className="text-emerald-400 mb-3" />
            ) : (
              <XCircle size={30} className="text-rose-400 mb-3" />
            )}
            <h3 className={`text-lg font-bold ${
              result.success ? "text-emerald-300" : "text-rose-300"
            }`}>
              {result.success ? "Payment successful" : "Transaction aborted"}
            </h3>
            <p className="text-sm text-slate-300 mt-2 break-words">
              {result.message || "No additional message provided."}
            </p>
          </div>

          <div className="flex items-center gap-2 mb-3 text-xs font-semibold text-slate-400 uppercase tracking-widest">
            <Terminal size={14} />
            Verification details
          </div>

          <div className="rounded-xl bg-[#0a1425] border border-slate-800 px-4">
            <AuditRow label="Stage" value={result.stage} />
            {result.qber !== null && result.qber !== undefined && (
              <AuditRow label="Measured QBER" value={`${result.qber}%`} />
            )}
            {result.settlement && (
              <>
                <AuditRow
                  label="Sender balance"
                  value={money(result.settlement.sender_balance)}
                />
                <AuditRow
                  label="Merchant balance"
                  value={money(result.settlement.payee_balance)}
                />
              </>
            )}
          </div>

          <button
            onClick={onReset}
            className="mt-5 w-full py-3 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 flex justify-center items-center gap-2 transition"
          >
            <RefreshCw size={16} /> Clear audit
          </button>
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center text-center py-14">
          <div className="p-6 rounded-full bg-cyan-500/5 border border-cyan-500/10 mb-6">
            <ShieldCheck size={43} strokeWidth={1.3} className="text-cyan-400" />
          </div>
          <h3 className="font-semibold text-lg">Awaiting transaction</h3>
          <p className="text-sm text-slate-400 mt-3 max-w-xs leading-relaxed">
            Configure your payment and attack scenarios, then execute to view the backend's verification results.
          </p>
          <div className="mt-7 flex items-center gap-2 text-xs text-slate-500">
            <span className="h-2 w-2 rounded-full bg-slate-600" />
            No transaction submitted
          </div>
        </div>
      )}
    </Card>
  );
}

export default function App() {
  const [payee, setPayee] = useState("merchant@upi");
  const [amount, setAmount] = useState("500");
  const [fiberLength, setFiberLength] = useState(15);
  const [eveActive, setEveActive] = useState(false);
  const [tamper, setTamper] = useState(false);
  const [replay, setReplay] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  const threatCount = [eveActive, tamper, replay].filter(Boolean).length;

  const resetAudit = () => {
    setResult(null);
    setError("");
  };

  const handlePayment = async (e) => {
    e.preventDefault();
    if (loading) return;

    const parsedAmount = Number(amount);

    if (!payee.trim() || !Number.isFinite(parsedAmount) || parsedAmount <= 0) {
      setError("Enter a valid payee VPA and a positive payment amount.");
      setResult(null);
      return;
    }

    setLoading(true);
    setResult(null);
    setError("");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          payee_vpa: payee.trim(),
          amount: parsedAmount,
          fiber_length_km: Number(fiberLength),
          tamper_payload: tamper,
          simulate_replay: replay,
          eavesdropper_active: eveActive,
        }),
      });

      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error(`Backend returned an invalid response (HTTP ${response.status}).`);
      }

      if (!response.ok) {
        const detail = data.detail;
        throw new Error(
          typeof detail === "string"
            ? detail
            : data.message || `Request failed (HTTP ${response.status}).`
        );
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "API_CONNECTION_ERROR");
    } finally {
      setLoading(false);
    }
  };

  const status = loading
    ? "Processing"
    : error
    ? "Error"
    : result
    ? result.success
      ? "Successful"
      : "Aborted"
    : "Standby";

  return (
    <div className="min-h-screen bg-[#070d19] text-slate-100">
      {/* Ambient background */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute -top-64 left-1/3 h-[550px] w-[550px] rounded-full bg-cyan-900/10 blur-[130px]" />
        <div className="absolute top-1/2 right-0 h-[400px] w-[400px] rounded-full bg-violet-900/10 blur-[120px]" />
      </div>

      {/* Header */}
      <header className="relative z-20 border-b border-slate-800/80 bg-[#0b1423]/90 backdrop-blur-xl">
        <div className="max-w-[1440px] mx-auto px-4 sm:px-8 h-[76px] flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 shadow-lg shadow-cyan-500/10">
              <ShieldCheck size={23} className="text-[#06111f]" />
            </div>
            <div>
              <div className="font-bold text-lg tracking-tight">
                Q-SHIELD <span className="text-cyan-400">BANKING</span>
              </div>
              <div className="text-[10px] tracking-[0.2em] text-slate-400">
                QUANTUM SECURITY CONSOLE
              </div>
            </div>
          </div>

          <div className="hidden md:flex items-center gap-7 text-sm text-slate-400">
            <span className="text-cyan-400 font-medium flex items-center gap-2">
              <Activity size={16} /> Dashboard
            </span>
            <span className="flex items-center gap-2">
              <LockKeyhole size={15} /> Security Lab
            </span>
            <span className="flex items-center gap-2">
              <Terminal size={15} /> Audit Console
            </span>
          </div>

          <div className="hidden sm:flex items-center gap-2 border border-emerald-500/20 bg-emerald-500/5 px-3 py-2 rounded-full">
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            <span className="text-xs text-emerald-300">Simulation Mode</span>
          </div>

          <button
            className="md:hidden p-2 rounded-lg border border-slate-700"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label="Toggle menu"
          >
            {menuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
        {menuOpen && (
          <div className="md:hidden px-5 py-4 border-t border-slate-800 text-sm text-slate-300 space-y-3">
            <p>Dashboard</p>
            <p>Security Lab</p>
            <p>Audit Console</p>
            <p className="text-emerald-400 text-xs">Simulation Mode</p>
          </div>
        )}
      </header>

      <main className="relative z-10 max-w-[1440px] mx-auto px-4 sm:px-8 py-7 sm:py-10">
        {/* Hero */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-5 mb-8">
          <div>
            <div className="flex items-center gap-2 text-xs text-cyan-400 font-medium tracking-wider uppercase mb-3">
              <span>Security Operations</span>
              <ChevronRight size={13} />
              <span className="text-slate-400">Payment Gateway</span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight">
              Quantum Payment <span className="text-cyan-400">Gateway</span>
            </h1>
            <p className="text-slate-400 text-sm sm:text-base mt-3 max-w-2xl">
              Simulate quantum-secured UPI transactions, evaluate adversarial threats, and inspect cryptographic verification results.
            </p>
          </div>
          <div className="flex items-center gap-2 text-xs text-slate-400 border border-slate-800 bg-[#101b2d] rounded-xl px-4 py-3 self-start">
            <Cpu size={16} className="text-violet-400" />
            FastAPI
            <span className="text-slate-600">/</span>
            Qiskit Aer
          </div>
        </div>

        {/* Metrics */}
        <div className="grid grid-cols-2 xl:grid-cols-4 gap-3 sm:gap-5 mb-6">
          <Metric
            icon={LockKeyhole}
            label="Security protocol"
            value="PQC + QKD"
            subtitle="Quantum security simulation"
            accent="cyan"
          />
          <Metric
            icon={Network}
            label="Optical fiber"
            value={`${fiberLength} km`}
            subtitle="Configured link distance"
            accent="violet"
          />
          <Metric
            icon={ShieldAlert}
            label="Threat vectors"
            value={`${threatCount} / 3`}
            subtitle="Enabled attack scenarios"
            accent={threatCount ? "amber" : "emerald"}
          />
          <Metric
            icon={Activity}
            label="Execution status"
            value={status}
            subtitle="Latest backend response"
            accent={error || (result && !result.success) ? "amber" : "emerald"}
          />
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
          {/* Left column */}
          <form onSubmit={handlePayment} className="xl:col-span-7 space-y-5">
            <Card>
              <SectionTitle
                icon={CreditCard}
                title="Transaction Details"
                subtitle="Configure the beneficiary and payment amount"
              />

              <div className="space-y-5">
                <div>
                  <label htmlFor="payee" className="block text-sm text-slate-300 mb-2">
                    Beneficiary UPI ID
                  </label>
                  <div className="relative">
                    <input
                      id="payee"
                      type="text"
                      value={payee}
                      onChange={(e) => setPayee(e.target.value)}
                      required
                      placeholder="merchant@upi"
                      className="w-full rounded-xl border border-slate-700 bg-[#0a1425] px-4 py-3.5 pr-11 text-white outline-none focus:border-cyan-500 focus:ring-2 focus:ring-cyan-500/10 transition"
                    />
                    <Fingerprint size={19} className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500" />
                  </div>
                </div>

                <div>
                  <label htmlFor="amount" className="block text-sm text-slate-300 mb-2">
                    Payment Amount
                  </label>
                  <div className="relative">
                    <IndianRupee size={20} className="absolute left-4 top-1/2 -translate-y-1/2 text-cyan-400" />
                    <input
                      id="amount"
                      type="number"
                      min="0.01"
                      step="0.01"
                      required
                      value={amount}
                      onChange={(e) => setAmount(e.target.value)}
                      className="w-full rounded-xl border border-slate-700 bg-[#0a1425] pl-12 pr-4 py-3.5 text-xl font-semibold text-white outline-none focus:border-cyan-500 focus:ring-2 focus:ring-cyan-500/10 transition"
                    />
                  </div>
                </div>
              </div>
            </Card>

            <Card>
              <SectionTitle
                icon={Network}
                title="Physical Quantum Channel"
                subtitle="Configure the simulated optical fiber link"
              />

              <div className="flex items-center justify-between mb-5">
                <span className="text-sm text-slate-400">Fiber distance</span>
                <span className="text-xl font-bold text-cyan-400">
                  {fiberLength} <span className="text-sm">km</span>
                </span>
              </div>

              <input
                aria-label="Fiber length in kilometers"
                type="range"
                min="1"
                max="120"
                value={fiberLength}
                onChange={(e) => setFiberLength(Number(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
              <div className="flex justify-between text-xs text-slate-500 mt-2">
                <span>1 km</span>
                <span>60 km</span>
                <span>120 km</span>
              </div>

              <div className="mt-7 rounded-xl bg-[#0a1425] border border-slate-800 p-4 sm:p-5">
                <div className="flex items-center justify-between gap-3">
                  <div className="text-center">
                    <div className="mx-auto w-11 h-11 flex items-center justify-center rounded-xl bg-cyan-500/10 text-cyan-400 mb-2">
                      <Server size={21} />
                    </div>
                    <p className="text-xs sm:text-sm font-semibold">Sender</p>
                    <p className="text-[10px] text-slate-500 mt-1">Node A</p>
                  </div>

                  <div className="flex-1 relative flex items-center">
                    <div className="w-full border-t-2 border-dashed border-cyan-500/50" />
                    <span className="absolute left-1/2 -translate-x-1/2 bg-[#0a1425] px-2 text-cyan-400">
                      <Zap size={20} />
                    </span>
                  </div>

                  <div className="text-center">
                    <div className="mx-auto w-11 h-11 flex items-center justify-center rounded-xl bg-violet-500/10 text-violet-400 mb-2">
                      <ShieldCheck size={21} />
                    </div>
                    <p className="text-xs sm:text-sm font-semibold">Gateway</p>
                    <p className="text-[10px] text-slate-500 mt-1">Node B</p>
                  </div>
                </div>
                <p className="text-center text-xs text-slate-500 mt-5">
                  Simulated quantum optical communication link
                </p>
              </div>
            </Card>

            <Card>
              <div className="flex items-start justify-between gap-3">
                <SectionTitle
                  icon={ShieldAlert}
                  title="Threat Simulations"
                  subtitle="Inject attacks to test security defenses"
                />
                {threatCount > 0 && (
                  <span className="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/20 px-2.5 py-1 rounded-full whitespace-nowrap">
                    {threatCount} active
                  </span>
                )}
              </div>

              <div className="space-y-3">
                <ThreatRow
                  icon={Eye}
                  title="Eavesdropping (Eve)"
                  description="Inject an active quantum-channel interceptor"
                  checked={eveActive}
                  onChange={setEveActive}
                />
                <ThreatRow
                  icon={AlertTriangle}
                  title="Payload Tampering"
                  description="Simulate man-in-the-middle amount modification"
                  checked={tamper}
                  onChange={setTamper}
                />
                <ThreatRow
                  icon={RefreshCw}
                  title="Replay Attack"
                  description="Attempt to reuse a transaction nonce"
                  checked={replay}
                  onChange={setReplay}
                />
              </div>

              <p className="mt-5 text-xs text-slate-500 leading-relaxed">
                These switches configure backend attack simulations. Actual detection and transaction outcomes are determined by FastAPI.
              </p>
            </Card>

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-gradient-to-r from-cyan-400 to-sky-500 hover:from-cyan-300 hover:to-sky-400 disabled:opacity-60 py-4 px-5 text-[#07111f] font-bold shadow-lg shadow-cyan-500/10 transition-all hover:shadow-cyan-500/20 flex justify-center items-center gap-3"
            >
              {loading ? (
                <>
                  <RefreshCw size={19} className="animate-spin" />
                  Executing Quantum Handshake...
                </>
              ) : (
                <>
                  <Zap size={20} fill="currentColor" />
                  Execute Quantum Payment
                  <ArrowRight size={19} />
                </>
              )}
            </button>
          </form>

          {/* Right column */}
          <div className="xl:col-span-5 space-y-5">
            <AuditPanel
              result={result}
              loading={loading}
              error={error}
              onReset={resetAudit}
            />

            <Card>
              <SectionTitle
                icon={Activity}
                title="Security Pipeline"
                subtitle="Conceptual verification stages"
              />

              <div className="space-y-0">
                {[
                  ["01", "Quantum key exchange", "QKD channel simulation"],
                  ["02", "Error-rate evaluation", "QBER security check"],
                  ["03", "Transaction authentication", "Payload integrity and signature"],
                  ["04", "Replay protection", "Nonce validation"],
                  ["05", "Settlement", "Final transaction decision"],
                ].map(([number, title, subtitle], index, array) => (
                  <div key={number} className="flex gap-4">
                    <div className="flex flex-col items-center">
                      <div className="w-9 h-9 rounded-lg bg-cyan-400/10 border border-cyan-500/20 text-cyan-400 text-xs font-semibold flex items-center justify-center">
                        {number}
                      </div>
                      {index < array.length - 1 && (
                        <div className="w-px flex-1 bg-slate-800 my-1" />
                      )}
                    </div>
                    <div className="pb-6">
                      <p className="text-sm font-medium text-slate-200">{title}</p>
                      <p className="text-xs text-slate-500 mt-1">{subtitle}</p>
                    </div>
                  </div>
                ))}
              </div>

              <p className="text-xs text-slate-500 border-t border-slate-800 pt-4">
                Illustrative pipeline only. Stage completion is not independently tracked by this interface.
              </p>
            </Card>

            <div className="rounded-2xl border border-cyan-500/20 bg-gradient-to-br from-cyan-500/10 to-violet-500/5 p-5">
              <div className="flex gap-3">
                <LockKeyhole size={21} className="text-cyan-400 shrink-0" />
                <div>
                  <h3 className="font-semibold text-sm text-cyan-100">
                    Research Simulation Environment
                  </h3>
                  <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                    This dashboard simulates quantum-safe banking mechanisms using your backend. It is not connected to a real UPI network or production banking infrastructure.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <footer className="mt-10 border-t border-slate-800 pt-6 pb-3 flex flex-col sm:flex-row justify-between gap-3 text-xs text-slate-500">
          <span>© 2026 Q-SHIELD · Quantum-Safe Banking Research</span>
          <span>React · FastAPI · Qiskit Aer</span>
        </footer>
      </main>
    </div>
  );
}
