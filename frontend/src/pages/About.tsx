import { motion } from 'framer-motion';
import { Server, BrainCircuit, Search, Database, ShieldAlert, Globe, Bell, ArrowDown } from 'lucide-react';

export default function About() {
  const pipelineSteps = [
    { name: "React Frontend", icon: <Globe className="w-8 h-8" />, desc: "Modern, responsive user interface for capturing input." },
    { name: "FastAPI Backend", icon: <Server className="w-8 h-8" />, desc: "High-performance REST API routing requests to the AI pipeline." },
    { name: "InputAgent (Gemini)", icon: <BrainCircuit className="w-8 h-8" />, desc: "Multimodal LLM that extracts context, transcribes audio, and performs initial scam detection." },
    { name: "Pattern Analysis", icon: <Search className="w-8 h-8" />, desc: "Deterministic regex engine scanning for known phishing links and urgency keywords." },
    { name: "Memory Agent", icon: <Database className="w-8 h-8" />, desc: "SQLite-backed historical context to track persistent or recurring scam campaigns." },
    { name: "Risk Assessor", icon: <ShieldAlert className="w-8 h-8" />, desc: "Aggregates scores from all previous agents to calculate a final quantitative risk score." },
    { name: "External Verification", icon: <Globe className="w-8 h-8" />, desc: "Cross-references identified entities (URLs, emails, phones) with external threat intel." },
    { name: "Warning Generator", icon: <Bell className="w-8 h-8" />, desc: "Produces tailored, actionable advice and generates TTS audio warnings for seniors." }
  ];

  return (
    <div className="max-w-3xl mx-auto py-8">
      <h1 className="text-3xl font-bold text-white mb-8 text-center">System Architecture</h1>
      
      <div className="flex flex-col items-center">
        {pipelineSteps.map((step, index) => (
          <div key={index} className="flex flex-col items-center w-full">
            <motion.div 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              className="glass-card w-full p-6 flex items-center gap-6"
            >
              <div className="p-4 bg-primary/10 rounded-full text-primary shrink-0">
                {step.icon}
              </div>
              <div>
                <h3 className="text-xl font-bold text-white">{step.name}</h3>
                <p className="text-gray-400 mt-1">{step.desc}</p>
              </div>
            </motion.div>
            
            {/* Render the down arrow for all except the last item */}
            {index < pipelineSteps.length - 1 && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.5, delay: (index * 0.1) + 0.05 }}
                className="py-3 text-gray-500"
              >
                <ArrowDown className="w-6 h-6 animate-pulse" />
              </motion.div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
