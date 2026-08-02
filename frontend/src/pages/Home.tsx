import { Link } from 'react-router-dom';
import { Shield, Lock, Zap, FileSearch } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Home() {
  const features = [
    {
      icon: <FileSearch className="w-6 h-6 text-primary" />,
      title: "Multimodal Analysis",
      description: "Analyze both text messages and audio recordings seamlessly."
    },
    {
      icon: <Zap className="w-6 h-6 text-primary" />,
      title: "Hybrid Architecture",
      description: "Combines Gemini's LLM power with fast, deterministic rule-based agents."
    },
    {
      icon: <Shield className="w-6 h-6 text-primary" />,
      title: "External Verification",
      description: "Cross-references numbers, emails, and URLs with external threat databases."
    },
    {
      icon: <Lock className="w-6 h-6 text-primary" />,
      title: "Actionable Intelligence",
      description: "Generates explicit warnings and recommended actions to keep seniors safe."
    }
  ];

  return (
    <div className="space-y-16 py-8">
      {/* Hero Section */}
      <section className="text-center space-y-6 max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <h1 className="text-5xl md:text-6xl font-extrabold tracking-tight text-white mb-4">
            Next-Gen Scam Defense <br />
            <span className="bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">
              Powered by AI
            </span>
          </h1>
          <p className="text-xl text-gray-400 max-w-2xl mx-auto">
            Guardian Angel is an agentic AI system designed to protect vulnerable individuals from sophisticated phishing, vishing, and smishing attacks.
          </p>
        </motion.div>
        
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="flex justify-center gap-4 pt-4"
        >
          <Link
            to="/detect"
            className="px-8 py-3 rounded-lg bg-primary hover:bg-blue-600 text-white font-semibold transition-all shadow-[0_0_20px_rgba(59,130,246,0.3)] hover:shadow-[0_0_30px_rgba(59,130,246,0.5)]"
          >
            Try Detection Sandbox
          </Link>
          <Link
            to="/dashboard"
            className="px-8 py-3 rounded-lg glass-card hover:bg-white/5 font-semibold transition-all"
          >
            View Dashboard
          </Link>
        </motion.div>
      </section>

      {/* Features Grid */}
      <section className="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto">
        {features.map((feature, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 * index }}
            className="glass-card p-6 flex gap-4 hover:border-primary/50 transition-colors"
          >
            <div className="p-3 bg-primary/10 rounded-lg h-fit">
              {feature.icon}
            </div>
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
              <p className="text-gray-400">{feature.description}</p>
            </div>
          </motion.div>
        ))}
      </section>
    </div>
  );
}
