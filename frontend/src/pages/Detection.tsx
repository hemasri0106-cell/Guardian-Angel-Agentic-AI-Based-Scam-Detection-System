import { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, ShieldAlert, CheckCircle, Search, Activity, Mic, FileText, Send, AlertTriangle } from 'lucide-react';

export default function Detection() {
  const [inputType, setInputType] = useState<'text' | 'audio'>('text');
  const [textInput, setTextInput] = useState('');
  const [audioFile, setAudioFile] = useState<File | null>(null);
  
  const [isProcessing, setIsProcessing] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const pipelineSteps = [
    "Input Received",
    "Gemini Analysis",
    "Pattern Analysis",
    "Memory Check",
    "Risk Assessment",
    "External Verification",
    "Warning Generated"
  ];

  const handleAnalyze = async () => {
    if (inputType === 'text' && !textInput.trim()) {
      setError("Please enter a message to analyze.");
      return;
    }
    if (inputType === 'audio' && !audioFile) {
      setError("Please upload an audio file.");
      return;
    }

    setError(null);
    setResult(null);
    setIsProcessing(true);
    setCurrentStep(0);

    // Simulate pipeline steps animation (since backend is synchronous, we fake the progress UX)
    const stepInterval = setInterval(() => {
      setCurrentStep(prev => {
        if (prev < pipelineSteps.length - 1) return prev + 1;
        clearInterval(stepInterval);
        return prev;
      });
    }, 800);

    try {
      let response;
      const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      if (inputType === 'text') {
        response = await axios.post(`${API_URL}/analyze`, { message: textInput });
      } else {
        const formData = new FormData();
        formData.append('file', audioFile as Blob);
        response = await axios.post(`${API_URL}/analyze-audio`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      }
      
      clearInterval(stepInterval);
      setCurrentStep(pipelineSteps.length);
      setResult(response.data);
    } catch (err: any) {
      clearInterval(stepInterval);
      setIsProcessing(false);
      setError(err.response?.data?.detail || err.message || "An error occurred during analysis.");
    } finally {
      setIsProcessing(false);
    }
  };

  const renderGauge = (score: number) => {
    const circumference = 2 * Math.PI * 45;
    const strokeDashoffset = circumference - (score / 100) * circumference;
    const color = score >= 85 ? '#EF4444' : score >= 60 ? '#F59E0B' : '#10B981';

    return (
      <div className="relative w-32 h-32 flex items-center justify-center">
        <svg className="w-full h-full transform -rotate-90">
          <circle cx="64" cy="64" r="45" className="stroke-gray-700" strokeWidth="8" fill="none" />
          <motion.circle 
            cx="64" cy="64" r="45"
            stroke={color}
            strokeWidth="8"
            fill="none"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.5, ease: "easeOut" }}
          />
        </svg>
        <div className="absolute text-3xl font-bold text-white">{score}</div>
      </div>
    );
  };

  return (
    <div className="grid lg:grid-cols-2 gap-8 max-w-6xl mx-auto py-8">
      {/* Left Column: Input */}
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Threat Detection</h1>
          <p className="text-gray-400">Analyze suspicious messages using the Guardian Angel pipeline.</p>
        </div>

        <div className="glass-card p-6">
          <div className="flex bg-black/40 rounded-lg p-1 mb-6 w-full max-w-xs">
            <button 
              onClick={() => setInputType('text')}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors flex items-center justify-center gap-2 ${inputType === 'text' ? 'bg-primary text-white shadow-lg' : 'text-gray-400 hover:text-white'}`}
            >
              <FileText className="w-4 h-4" /> Text
            </button>
            <button 
              onClick={() => setInputType('audio')}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors flex items-center justify-center gap-2 ${inputType === 'audio' ? 'bg-primary text-white shadow-lg' : 'text-gray-400 hover:text-white'}`}
            >
              <Mic className="w-4 h-4" /> Audio
            </button>
          </div>

          {inputType === 'text' ? (
            <textarea
              className="w-full h-40 bg-black/20 border border-white/10 rounded-lg p-4 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all resize-none"
              placeholder="Paste the suspicious message here..."
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
            />
          ) : (
            <div className="border-2 border-dashed border-white/20 rounded-lg p-12 text-center hover:border-primary/50 transition-colors bg-black/20">
              <input
                type="file"
                accept=".mp3,.wav"
                className="hidden"
                id="audio-upload"
                onChange={(e) => setAudioFile(e.target.files?.[0] || null)}
              />
              <label htmlFor="audio-upload" className="cursor-pointer flex flex-col items-center">
                <Mic className="w-12 h-12 text-gray-400 mb-4" />
                <span className="text-gray-300 font-medium">Click to upload audio</span>
                <span className="text-gray-500 text-sm mt-2">MP3 or WAV files only</span>
                {audioFile && (
                  <div className="mt-4 px-4 py-2 bg-primary/20 text-primary rounded-md text-sm font-medium">
                    Selected: {audioFile.name}
                  </div>
                )}
              </label>
            </div>
          )}

          {error && (
            <div className="mt-4 p-4 bg-red-500/10 border border-red-500/20 rounded-lg flex items-start gap-3">
              <AlertTriangle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
              <p className="text-red-400 text-sm">{error}</p>
            </div>
          )}

          <button
            onClick={handleAnalyze}
            disabled={isProcessing}
            className="w-full mt-6 py-3 rounded-lg bg-primary hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold transition-all shadow-[0_0_15px_rgba(59,130,246,0.3)] flex items-center justify-center gap-2"
          >
            {isProcessing ? (
              <span className="flex items-center gap-2">
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Analyzing...
              </span>
            ) : (
              <span className="flex items-center gap-2">
                <Send className="w-5 h-5" /> Analyze Threat
              </span>
            )}
          </button>
        </div>
        
        {/* Processing Pipeline Card */}
        <AnimatePresence>
          {(isProcessing || result) && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              className="glass-card p-6 overflow-hidden"
            >
              <h3 className="text-lg font-semibold text-white mb-4">Processing Pipeline</h3>
              <div className="space-y-1">
                {pipelineSteps.map((step, index) => (
                  <div key={index} className="flex flex-col">
                    <div className="flex items-center gap-3">
                      {index < currentStep ? (
                        <CheckCircle className="w-5 h-5 text-green-400" />
                      ) : index === currentStep && isProcessing ? (
                        <div className="w-5 h-5 border-2 border-primary/30 border-t-primary rounded-full animate-spin" />
                      ) : (
                        <div className="w-5 h-5 rounded-full border-2 border-gray-600" />
                      )}
                      <span className={`${index <= currentStep ? 'text-white' : 'text-gray-500'} font-medium`}>
                        {step}
                      </span>
                    </div>
                    {index < pipelineSteps.length - 1 && (
                      <div className="ml-2.5 w-0.5 h-6 bg-gray-700 my-1" />
                    )}
                  </div>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Right Column: Results */}
      <div>
        <AnimatePresence>
          {result && (
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="space-y-6"
            >
              {/* Top Summary Card */}
              <div className="glass-card p-6 border-t-4" 
                style={{ borderTopColor: result.risk_assessment?.risk_score_final >= 85 ? '#EF4444' : result.risk_assessment?.risk_score_final >= 60 ? '#F59E0B' : '#10B981' }}
              >
                <div className="flex justify-between items-start">
                  <div>
                    <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                      {result.scam_detection?.is_scam ? (
                         <><ShieldAlert className="w-8 h-8 text-red-400" /> Threat Detected</>
                      ) : (
                         <><Shield className="w-8 h-8 text-green-400" /> Safe Message</>
                      )}
                    </h2>
                    <div className="mt-4 space-y-2">
                      <div className="flex items-center gap-2">
                        <span className="text-gray-400">Risk Level:</span>
                        <span className={`px-3 py-1 rounded-full text-sm font-bold bg-black/40 ${
                          result.risk_assessment?.risk_level === 'Critical' ? 'text-red-400' :
                          result.risk_assessment?.risk_level === 'High' ? 'text-yellow-400' : 'text-green-400'
                        }`}>
                          {result.risk_assessment?.risk_level || 'Unknown'}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-gray-400">Scam Type:</span>
                        <span className="text-white font-medium">{result.scam_detection?.scam_type || 'None'}</span>
                      </div>
                    </div>
                  </div>
                  {renderGauge(result.risk_assessment?.risk_score_final || 0)}
                </div>
              </div>

              {/* Evidence Details */}
              {(result.scam_detection?.reason?.length > 0) && (
                <div className="glass-card p-6">
                  <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                    <Search className="w-5 h-5 text-primary" /> Evidence & Indicators
                  </h3>
                  <ul className="space-y-3">
                    {result.scam_detection.reason.map((r: string, i: number) => (
                      <li key={i} className="flex items-start gap-3 bg-black/20 p-3 rounded-lg border border-white/5">
                        <AlertTriangle className="w-4 h-4 text-yellow-400 mt-0.5 shrink-0" />
                        <span className="text-gray-300 text-sm">{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Action Plan */}
              <div className="glass-card p-6 bg-gradient-to-br from-card to-blue-900/20">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <Activity className="w-5 h-5 text-blue-400" /> Recommended Action
                </h3>
                <p className="text-lg text-white font-medium mb-4">
                  {result.communication_action?.recommended_action || 'No action required.'}
                </p>
                <div className="p-4 bg-black/40 rounded-lg border border-white/10">
                  <div className="text-sm text-gray-400 mb-2">Warning Message:</div>
                  <p className="text-gray-200 italic">"{result.communication_action?.warning_message}"</p>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
