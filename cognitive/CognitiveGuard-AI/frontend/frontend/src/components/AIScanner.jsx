import { motion } from "framer-motion"

function AIScanner() {
  return (
    <div className="relative flex items-center justify-center h-64">
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 12, ease: "linear" }}
        className="absolute w-60 h-60 rounded-full border border-cyan-400/30"
      />

      <motion.div
        animate={{ rotate: -360 }}
        transition={{ repeat: Infinity, duration: 8, ease: "linear" }}
        className="absolute w-48 h-48 rounded-full border-2 border-dashed border-cyan-300/40"
      />

      <motion.div
        animate={{ scale: [1, 1.18, 1], opacity: [0.4, 0.8, 0.4] }}
        transition={{ repeat: Infinity, duration: 2 }}
        className="absolute w-36 h-36 rounded-full bg-cyan-400/20 blur-2xl"
      />

      <motion.div
        animate={{ scale: [1, 1.08, 1] }}
        transition={{ repeat: Infinity, duration: 1.8 }}
        className="w-24 h-24 rounded-full bg-gradient-to-r from-cyan-400 to-blue-600 shadow-[0_0_60px_rgba(34,211,238,0.9)]"
      />

      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 4, ease: "linear" }}
        className="absolute w-60 h-60"
      >
        <div className="absolute top-1/2 left-1/2 w-1/2 h-[2px] bg-gradient-to-r from-cyan-400 to-transparent origin-left" />
      </motion.div>
    </div>
  )
}

export default AIScanner