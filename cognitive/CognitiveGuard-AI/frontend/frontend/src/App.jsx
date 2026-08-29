import axios from "axios"
import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import {
  ShieldAlert,
  Brain,
  Terminal,
  ScanLine,
  AlertTriangle,
  Zap,
  MessageSquare,
  Mail,
  Link2,
  ImageUp,
  ChevronDown,
  UploadCloud,
  CheckCircle,
  Activity,
  Eye,
  Lock,
} from "lucide-react"
import {
  RadarChart as ReRadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
} from "recharts"

import AIScanner from "./components/AIScanner"
import StatusBar from "./components/StatusBar"

const tabs = [
  { id: "message", label: "Message", icon: MessageSquare },
  { id: "email", label: "Email", icon: Mail },
  { id: "url", label: "URL", icon: Link2 },
  { id: "image", label: "Screenshot", icon: ImageUp },
]

const defaultRadarData = [
  { factor: "Fear", value: 10 },
  { factor: "Urgency", value: 10 },
  { factor: "Authority", value: 10 },
  { factor: "Reward", value: 10 },
  { factor: "Trust Abuse", value: 10 },
  { factor: "Pressure", value: 10 },
]


const scannerLogs = [
  "Initializing AI Engine...",
  "Analyzing semantic patterns...",
  "Detecting urgency manipulation...",
  "Evaluating phishing indicators...",
  "Scanning psychological pressure...",
  "Mapping attacker intention...",
  "Generating threat intelligence...",
  "Warning generated successfully.",
]

function App() {
  const [activeTab, setActiveTab] = useState("message")
  const [analysisResult, setAnalysisResult] = useState(null)
  const radarData = analysisResult?.radar_scores
  ? Object.entries(analysisResult.radar_scores).map(([factor, value]) => ({
      factor,
      value,
    }))
  : defaultRadarData
  const [input, setInput] = useState("")
  const [analyzing, setAnalyzing] = useState(false)
  const [showResult, setShowResult] = useState(false)
  const [visibleLogs, setVisibleLogs] = useState([])
  const [progress, setProgress] = useState(0)
  const [deepOpen, setDeepOpen] = useState(false)
  const [imagePreview, setImagePreview] = useState(null)
  const [imageFile, setImageFile] = useState(null)

  const handleAnalyze = async () => {
  setAnalyzing(true)
  setShowResult(false)
  setVisibleLogs([scannerLogs[0]])
  setProgress(0)
  setAnalysisResult(null)

  scannerLogs.slice(1).forEach((log, index) => {
  setTimeout(() => {
    setVisibleLogs((prev) => [...prev, log])
    setProgress(Math.round(((index + 2) / scannerLogs.length) * 100))
  }, (index + 1) * 550)
})

  try {
    let response

    if (activeTab === "image") {
      if (!imageFile) {
       alert("Please upload a screenshot first.")
       setAnalyzing(false)
       return
      }
     const formData = new FormData()
     formData.append("image", imageFile)

     response = await axios.post(
    "http://127.0.0.1:5000/analyze-screenshot",
     formData
    )
    } else if (activeTab === "email") {
      response = await axios.post("http://127.0.0.1:5000/analyze-email", {
      text: input,
    })
    } else if (activeTab === "url") {
    response = await axios.post("http://127.0.0.1:5000/analyze-url", {
    text: input,
    })
    } else {
    response = await axios.post("http://127.0.0.1:5000/analyze-message", {
    text: input,
  })
}

    console.log(response.data)
    setAnalysisResult(response.data)

    setTimeout(() => {
      setAnalyzing(false)
      setShowResult(true)
    }, scannerLogs.length * 600)
  } catch (error) {
    console.error("Backend error:", error)
    setAnalyzing(false)
  }
}
  const handleImageUpload = (e) => {
    const file = e.target.files[0]
    if (file) {
      setImageFile(file)
      setImagePreview(URL.createObjectURL(file))
    }
  }

  return (
    <div className="min-h-screen overflow-hidden bg-[#020617] text-white relative">
      <div className="particle-layer absolute inset-0 pointer-events-none" />
      <div className="absolute inset-0 cyber-grid" />

      <motion.div
        animate={{ x: [0, 40, 0], y: [0, -30, 0] }}
        transition={{ repeat: Infinity, duration: 8 }}
        className="absolute top-20 left-20 w-72 h-72 bg-cyan-500/20 rounded-full blur-3xl"
      />

      <motion.div
        animate={{ x: [0, -40, 0], y: [0, 30, 0] }}
        transition={{ repeat: Infinity, duration: 9 }}
        className="absolute bottom-20 right-20 w-80 h-80 bg-red-500/20 rounded-full blur-3xl"
      />

      <div className="relative z-10 p-6 lg:p-8">
        <motion.div
          initial={{ opacity: 0, y: -35 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-8"
        >
          <div className="inline-flex items-center gap-3 px-5 py-2 rounded-full border border-cyan-400/30 bg-cyan-400/10 text-cyan-300 mb-5 shadow-[0_0_30px_rgba(34,211,238,0.25)]">
            <ShieldAlert size={18} />
            AI Cyber Threat Intelligence Platform
          </div>

          <h1 className="text-5xl lg:text-7xl font-black bg-gradient-to-r from-cyan-300 via-blue-400 to-red-400 text-transparent bg-clip-text drop-shadow-[0_0_30px_rgba(34,211,238,0.65)]">
            CognitiveGuard AI
          </h1>

          <p className="text-gray-400 mt-4 text-lg">
            Explainable Multi-Platform Social Engineering Detection System
          </p>
        </motion.div>

        <StatusBar />

        <div className="max-w-7xl mx-auto mb-6 flex flex-wrap justify-center gap-3">
          {tabs.map((tab) => {
            const Icon = tab.icon

            return (
              <motion.button
                key={tab.id}
                whileHover={{ y: -3 }}
                whileTap={{ scale: 0.96 }}
                onClick={() => {
                  setActiveTab(tab.id)
                  setShowResult(false)
                  setInput("")
                  setImagePreview(null)
                  setImageFile(null)
                  setVisibleLogs([])
                  setProgress(0)
                  setAnalysisResult(null)
                  setProgress(12)
                }}
                className={`flex items-center gap-2 px-5 py-3 rounded-2xl border transition-all ${
                  activeTab === tab.id
                    ? "bg-cyan-400 text-black border-cyan-300 shadow-[0_0_25px_rgba(34,211,238,0.55)]"
                    : "bg-white/5 border-white/10 text-gray-300 hover:border-cyan-400/40"
                }`}
              >
                <Icon size={18} />
                {tab.label}
              </motion.button>
            )
          })}
        </div>

        <div className="max-w-7xl mx-auto grid grid-cols-1 xl:grid-cols-3 gap-6 items-start">
          <motion.div
            initial={{ opacity: 0, x: -40 }}
            animate={{ opacity: 1, x: 0 }}
            className="xl:col-span-2 rounded-3xl border border-cyan-400/20 bg-white/5 backdrop-blur-xl p-6 lg:p-7 shadow-[0_0_45px_rgba(34,211,238,0.15)]"
          >
            <div className="flex items-center gap-3 mb-5">
              <ScanLine className="text-cyan-300" />

              <h2 className="text-2xl font-bold text-cyan-300">
                {activeTab === "message" && "Suspicious Message Analyzer"}
                {activeTab === "email" && "Email Phishing Analyzer"}
                {activeTab === "url" && "URL & Link Threat Analyzer"}
                {activeTab === "image" && "Screenshot Scam Analyzer"}
              </h2>
            </div>

            {activeTab !== "image" ? (
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={
                  activeTab === "message"
                    ? "Paste suspicious SMS, WhatsApp message, or scam text here..."
                    : activeTab === "email"
                    ? "Paste suspicious email subject and body here..."
                    : "Paste suspicious URL here, example: https://paytm-security-login.xyz"
                }
                className="w-full h-44 rounded-2xl bg-black/40 border border-cyan-400/30 p-5 text-white outline-none resize-none focus:border-cyan-300 focus:shadow-[0_0_28px_rgba(34,211,238,0.3)] transition-all"
              />
            ) : (
              <label className="h-44 rounded-2xl border-2 border-dashed border-cyan-400/40 bg-black/40 flex flex-col items-center justify-center cursor-pointer hover:border-cyan-300 hover:shadow-[0_0_30px_rgba(34,211,238,0.25)] transition-all">
                <UploadCloud className="text-cyan-300 mb-3" size={42} />

                <p className="text-cyan-200 font-bold">
                  Drop suspicious screenshot here
                </p>

                <p className="text-gray-400 text-sm mt-2">
                  Email screenshot, WhatsApp scam, fake banking SMS
                </p>

                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleImageUpload}
                />

                {imagePreview && (
                  <img
                    src={imagePreview}
                    className="mt-4 h-20 rounded-xl border border-cyan-400/30"
                    alt="Uploaded screenshot preview"
                  />
                )}
              </label>
            )}

            <motion.button
              whileHover={{
                scale: 1.02,
                boxShadow: "0 0 45px rgba(34,211,238,0.7)",
              }}
              whileTap={{ scale: 0.97 }}
              onClick={handleAnalyze}
              className="mt-6 w-full py-4 rounded-2xl bg-gradient-to-r from-cyan-400 to-blue-600 text-black font-black tracking-widest"
            >
              ANALYZE THREAT
            </motion.button>

            <AnalysisOutput
             analyzing={analyzing}
             showResult={showResult}
             visibleLogs={visibleLogs}
             progress={progress}
             result={analysisResult}
            />

            {!showResult && !analyzing && <PreAnalysisPanel />}

            {showResult && (
              <LeftPanelResults
              result={analysisResult}
              deepOpen={deepOpen}
              setDeepOpen={setDeepOpen}
              />
            )}
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            className="rounded-3xl border border-red-400/20 bg-white/5 backdrop-blur-xl p-6 shadow-[0_0_45px_rgba(239,68,68,0.15)]"
          >
            <div className="flex items-center gap-3 mb-5">
              <Brain className="text-red-400" />

              <h2 className="text-xl font-bold text-red-300">
                Threat Intelligence
              </h2>
            </div>

            <AIScanner />
            <ThreatMeter score={analysisResult?.threat_score || 10} />

            <div className="grid grid-cols-2 gap-3 mt-6">
                  <InfoCard title="Threat Level" value={analysisResult?.threat_level || "READY"} danger={analysisResult?.threat_level === "HIGH"} />
                  <InfoCard title="Confidence" value={analysisResult ? `${analysisResult.confidence}%` : "0%"} />
                  <InfoCard title="Attack Goal" value={analysisResult?.attack_goal || "Pending"} />
                  <InfoCard title="Trigger" value={analysisResult?.psychological_trigger || "Pending"} />
            </div>

            <div className="mt-6 h-72 rounded-2xl border border-cyan-400/20 bg-black/40 p-3">
              <p className="text-cyan-300 font-bold mb-2">
                Emotional Manipulation Radar
              </p>

              <ResponsiveContainer width="100%" height="90%">
                <ReRadarChart data={radarData}>
                  <PolarGrid stroke="#155e75" />

                  <PolarAngleAxis
                    dataKey="factor"
                    tick={{ fill: "#a5f3fc", fontSize: 11 }}
                  />

                  <PolarRadiusAxis
                    angle={90}
                    domain={[0, 100]}
                    tick={false}
                    axisLine={false}
                  />

                  <Radar
                    name="Threat"
                    dataKey="value"
                    stroke="#22d3ee"
                    fill="#22d3ee"
                    fillOpacity={0.35}
                  />
                </ReRadarChart>
              </ResponsiveContainer>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  )
}

function PreAnalysisPanel() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      className="mt-7 space-y-4"
    >
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <FeatureCard
          icon={<MessageSquare />}
          title="01 Input Analysis"
          text="Paste message, email, URL, or screenshot for intelligent inspection."
        />
        <FeatureCard
          icon={<Activity />}
          title="02 AI Threat Scan"
          text="System checks phishing patterns, emotional pressure, and attack intent."
        />
        <FeatureCard
          icon={<Eye />}
          title="03 Explainable Report"
          text="Dashboard explains why content is safe, suspicious, or dangerous."
        />
      </div>

      <div className="rounded-3xl border border-cyan-400/20 bg-black/40 p-5">
        <div className="flex items-center gap-3 text-cyan-300 mb-4">
          <Lock />
          <h3 className="text-xl font-bold">System Coverage</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 text-sm">
          <MiniStatus label="SMS / Message" value="Ready" />
          <MiniStatus label="Email Phishing" value="Ready" />
          <MiniStatus label="URL Threat" value="Ready" />
          <MiniStatus label="Screenshot OCR" value="Ready" />
        </div>
      </div>
    </motion.div>
  )
}

function FeatureCard({ icon, title, text }) {
  return (
    <motion.div
      whileHover={{
        y: -6,
        scale: 1.02,
        boxShadow: "0 0 35px rgba(34,211,238,0.25)",
      }}
      className="rounded-2xl border border-cyan-400/20 bg-cyan-500/10 p-5"
    >
      <div className="text-cyan-300 mb-3">{icon}</div>
      <p className="text-cyan-300 font-bold mb-2">{title}</p>
      <p className="text-gray-400 text-sm">{text}</p>
    </motion.div>
  )
}

function MiniStatus({ label, value }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <p className="text-gray-400">{label}</p>
      <p className="text-green-400 font-bold">● {value}</p>
    </div>
  )
}

function AnalysisOutput({ analyzing, showResult, visibleLogs, progress,result }) {
  return (
    <div className="mt-7 rounded-2xl border border-cyan-400/20 bg-gradient-to-br from-[#07111f] to-[#020617] p-5 min-h-64 relative overflow-hidden shadow-[0_0_35px_rgba(34,211,238,0.08)]">
      <AnimatePresence>
        {analyzing ? (
          <motion.div
            key="terminal"
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -18 }}
          >
            <motion.div
              animate={{ x: ["-100%", "100%"] }}
              transition={{ repeat: Infinity, duration: 1.6 }}
              className="absolute top-0 left-0 h-full w-1/3 bg-gradient-to-r from-transparent via-cyan-400/10 to-transparent"
            />

            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3 text-green-400">
                <Terminal size={20} />
                <span className="font-mono">LIVE THREAT TERMINAL</span>
              </div>

              <span className="text-cyan-300 font-mono">{progress}%</span>
            </div>

            <div className="space-y-2 font-mono text-sm min-h-40">
              {visibleLogs.map((log, index) => (
                <motion.p
                  key={index}
                  initial={{ opacity: 0, x: -12 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="text-green-400"
                >
                  <span className="text-gray-500">
                    [{new Date().toLocaleTimeString()}]
                  </span>{" "}
                  {log}
                  {index === visibleLogs.length - 1 && (
                    <motion.span
                      animate={{ opacity: [0, 1, 0] }}
                      transition={{ repeat: Infinity, duration: 0.8 }}
                    >
                      █
                    </motion.span>
                  )}
                </motion.p>
              ))}
            </div>

            <div className="mt-5 h-3 rounded-full bg-gray-800 overflow-hidden">
              <motion.div
                animate={{ width: `${progress}%` }}
                className="h-full bg-gradient-to-r from-green-400 via-cyan-400 to-red-500"
              />
            </div>
          </motion.div>
        ) : showResult ? (
          <motion.div
            key="summary"
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -18 }}
          >
            <div className="flex items-center gap-3 text-red-400 mb-4">
              <CheckCircle />
              <h3 className="text-xl font-bold">AI Threat Analysis Complete</h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="rounded-2xl border border-red-400/30 bg-red-500/10 p-4">
                <p className="text-gray-400 text-sm">Classification</p>
                <p className="text-red-400 text-2xl font-black">
                  {result?.classification || "UNKNOWN"}
                </p>
              </div>

              <div className="rounded-2xl border border-cyan-400/30 bg-cyan-500/10 p-4">
                <p className="text-gray-400 text-sm">Primary Tactic</p>
                <p className="text-cyan-300 text-2xl font-black">
                  {result?.psychological_trigger || "None"}
                </p>
              </div>

              <div className="rounded-2xl border border-yellow-400/30 bg-yellow-500/10 p-4">
                <p className="text-gray-400 text-sm">Risk Category</p>
                <p className="text-yellow-300 text-2xl font-black">{result?.raw_prediction || "Pending"}</p>
              </div>
            </div>

            <div className="mt-5 rounded-2xl border border-white/10 bg-black/40 p-4">
              <p className="text-cyan-300 font-bold mb-2">Quick AI Reasoning</p>
              <div className="text-gray-300 space-y-2">
              {result?.deep_explanation?.length > 0 ? (
              result.deep_explanation.map((reason, index) => (
              <p key={index}>• {reason}</p> ))) : (
              <p>No strong suspicious reasoning found.</p> )}
            </div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="idle"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="min-h-52 flex flex-col items-center justify-center text-center opacity-90"
          >
            <p className="text-xs text-cyan-500 mt-4 animate-pulse">
            CognitiveGuard Neural Engine Standby
            </p>
            <ScanLine className="text-cyan-300 mb-3" size={42} />
            <p className="text-cyan-300 font-bold text-lg">AI Engine Ready</p>
            <p className="text-gray-400 mt-2">
              Enter suspicious content and start threat analysis.
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

function LeftPanelResults({ result, deepOpen, setDeepOpen }) {
  const isSafe = result?.classification === "SAFE"

  if (isSafe) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 25 }}
        animate={{ opacity: 1, y: 0 }}
        className="mt-7 grid grid-cols-1 lg:grid-cols-3 gap-4"
      >
        <ResultCard
          icon={<CheckCircle />}
          title="Message Looks Safe"
          points={result?.safety_recommendations || ["No strong phishing pattern detected."]}
        />

        <ResultCard
          icon={<ShieldAlert />}
          title="Safety Status"
          points={[
            `Threat level is ${result?.threat_level || "LOW"}`,
            `Confidence: ${result?.confidence || 0}%`,
            `Attack goal: ${result?.attack_goal || "None detected"}`,
          ]}
        />

        <ResultCard
          icon={<CheckCircle />}
          title="AI Explanation"
          points={result?.deep_explanation?.length ? result.deep_explanation : ["No dangerous pattern detected."]}
        />
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 25 }}
      animate={{ opacity: 1, y: 0 }}
      className="mt-7 grid grid-cols-1 lg:grid-cols-3 gap-4"
    >
      <ResultCard
        icon={<AlertTriangle />}
        title="Why Dangerous"
        points={result?.deep_explanation?.length ? result.deep_explanation : ["Suspicious pattern detected."]}
      />

      <HighlightedMessage highlightedWords={result?.highlighted_words || []} />

      <motion.div
        whileHover={{
          y: -6,
          scale: 1.02,
          boxShadow: "0 0 35px rgba(34,211,238,0.25)",
        }}
        className="rounded-3xl border border-cyan-400/20 bg-white/5 backdrop-blur-xl p-6"
      >
        <div
          onClick={() => setDeepOpen(!deepOpen)}
          className="flex justify-between items-center cursor-pointer"
        >
          <div className="flex items-center gap-3 text-cyan-300">
            <Zap />
            <h3 className="text-lg font-bold">Deep Explainability</h3>
          </div>

          <ChevronDown className={`${deepOpen ? "rotate-180" : ""} transition`} />
        </div>

        <AnimatePresence>
          {deepOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-5 space-y-3 text-gray-300 text-sm"
            >
              {(result?.deep_explanation || []).map((line, index) => (
                <p key={index}>• {line}</p>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </motion.div>
  )
}

function ThreatMeter({ score }) {
  const radius = 76
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="relative w-56 h-56 mx-auto">
      <motion.div
        animate={{ scale: [1, 1.06, 1] }}
        transition={{ repeat: Infinity, duration: 1.8 }}
        className="absolute inset-0 rounded-full bg-red-500/10 blur-xl"
      />

      <svg className="w-full h-full rotate-[-90deg]">
        <circle
          cx="112"
          cy="112"
          r={radius}
          stroke="#1f2937"
          strokeWidth="14"
          fill="transparent"
        />

        <motion.circle
          cx="112"
          cy="112"
          r={radius}
          stroke="url(#grad)"
          strokeWidth="14"
          fill="transparent"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.8 }}
        />

        <defs>
          <linearGradient id="grad">
            <stop offset="0%" stopColor="#22d3ee" />
            <stop offset="60%" stopColor="#facc15" />
            <stop offset="100%" stopColor="#ef4444" />
          </linearGradient>
        </defs>
      </svg>

      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <p className="text-5xl font-black text-red-400">{score}%</p>
        <p className="text-gray-400 text-sm">Threat Score</p>
      </div>
    </div>
  )
}

function InfoCard({ title, value, danger }) {
  return (
    <motion.div
      whileHover={{
        y: -6,
        scale: 1.02,
        boxShadow: "0 0 35px rgba(34,211,238,0.25)",
      }}
      className="rounded-2xl bg-black/40 border border-white/10 p-4"
    >
      <p className="text-gray-400 text-sm">{title}</p>

      <p
        className={`text-lg font-bold ${
          danger ? "text-red-400" : "text-cyan-300"
        }`}
      >
        {value}
      </p>
    </motion.div>
  )
}

function ResultCard({ icon, title, points }) {
  return (
    <motion.div
      whileHover={{
        y: -6,
        scale: 1.02,
        boxShadow: "0 0 35px rgba(34,211,238,0.25)",
      }}
      className="rounded-3xl border border-cyan-400/20 bg-white/5 backdrop-blur-xl p-6 shadow-[0_0_35px_rgba(34,211,238,0.12)]"
    >
      <div className="flex items-center gap-3 text-cyan-300 mb-4">
        {icon}
        <h3 className="text-lg font-bold">{title}</h3>
      </div>

      <ul className="space-y-3 text-gray-300 text-sm">
        {points.map((point, index) => (
          <li key={index}>• {point}</li>
        ))}
      </ul>
    </motion.div>
  )
}
function HighlightedMessage({ highlightedWords }) {
  return (
    <motion.div
      whileHover={{
        y: -6,
        scale: 1.02,
        boxShadow: "0 0 35px rgba(34,211,238,0.25)",
      }}
      className="rounded-3xl border border-cyan-400/20 bg-white/5 backdrop-blur-xl p-6"
    >
      <div className="flex items-center gap-3 text-cyan-300 mb-4">
        <ScanLine />
        <h3 className="text-lg font-bold">
          Highlighted Manipulation Words
        </h3>
      </div>

      {highlightedWords.length > 0 ? (
        <div className="space-y-3 text-sm text-gray-300">
          {highlightedWords.map((item, index) => (
            <p key={index}>
              <span className="highlight-red">{item.word}</span> →{" "}
              {item.meaning}
            </p>
          ))}
        </div>
      ) : (
        <p className="text-gray-400 text-sm">
          No risky manipulation keywords were detected.
        </p>
      )}
    </motion.div>
  )
}
export default App