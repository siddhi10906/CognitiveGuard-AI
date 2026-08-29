function StatusBar() {
  return (
    <div className="max-w-7xl mx-auto mb-6 rounded-2xl border border-cyan-400/20 bg-black/40 backdrop-blur-xl p-4 flex flex-wrap gap-4 justify-between text-sm shadow-[0_0_30px_rgba(34,211,238,0.12)]">
      <div className="text-green-400">● SYSTEM STATUS: ONLINE</div>
      <div className="text-cyan-300">● AI ENGINE: ACTIVE</div>
      <div className="text-yellow-300">● THREAT ANALYSIS: RUNNING</div>
      <div className="text-red-400">● EXPLAINABLE AI MODE</div>
    </div>
  )
}

export default StatusBar