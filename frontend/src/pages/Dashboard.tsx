import { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, Clock, ShieldAlert, Target, Users, Zap } from 'lucide-react';
import { 
  XAxis, YAxis, Tooltip as RechartsTooltip,
  BarChart, Bar, Legend, PieChart, Pie, Cell, LabelList
} from 'recharts';

const formatLatency = (val: number) => {
  if (val === 0) return "0 ms";
  if (val < 1000) return `${Math.round(val * 100) / 100} ms`;
  return `${(val / 1000).toFixed(2)} s`;
};

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

  useEffect(() => {
    axios.get(`${API_URL}/metrics`)
      .then(res => {
        setData(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to fetch metrics:", err);
        setError("Failed to load dashboard data. Is the backend running?");
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div className="text-center text-gray-400 mt-20">Loading dashboard...</div>;
  }

  if (error || !data) {
    return <div className="text-center text-red-400 mt-20">{error || "No data available."}</div>;
  }

  const { summary, executionTimeData, riskDistData, scamTypeData, memory_hits } = data;

  const kpis = [
    { title: "Total Processed", value: summary.dataset_size, change: "", icon: <Activity className="w-5 h-5 text-blue-400" /> },
    { title: "Avg Latency", value: `${(summary.average_latency_ms / 1000).toFixed(2)}s`, change: "", icon: <Clock className="w-5 h-5 text-yellow-400" /> },
    { title: "Threats Blocked", value: summary.true_positives, change: "", icon: <ShieldAlert className="w-5 h-5 text-red-400" /> },
    { title: "Accuracy", value: `${(summary.accuracy * 100).toFixed(1)}%`, change: "", icon: <Target className="w-5 h-5 text-green-400" /> },
  ];

  const COLORS = ['#EF4444', '#F59E0B', '#3B82F6', '#10B981', '#8B5CF6', '#EC4899'];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white">Security Operations Center</h1>
          <p className="text-gray-400">Real-time system telemetry and threat intelligence.</p>
        </div>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, i) => (
          <div key={i} className="glass-card p-6 flex flex-col justify-between">
            <div className="flex justify-between items-start mb-4">
              <div className="p-2 bg-white/5 rounded-lg">{kpi.icon}</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white mb-1">{kpi.value}</div>
              <div className="text-sm text-gray-400">{kpi.title}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Execution Time */}
        <div className="glass-card p-6">
          <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
            <Zap className="w-5 h-5 text-yellow-400" />
            Agent Execution Latency
          </h3>
          <div className="h-72 flex justify-center items-center overflow-hidden">
              <BarChart width={500} height={280} data={executionTimeData} layout="vertical" margin={{ top: 0, right: 30, left: 100, bottom: 0 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} tick={{fill: '#9CA3AF', fontSize: 12}} />
                <RechartsTooltip 
                  cursor={{fill: 'rgba(255,255,255,0.05)'}}
                  contentStyle={{backgroundColor: '#151C2C', borderColor: '#374151', borderRadius: '8px'}}
                  formatter={(value: number) => [formatLatency(value), 'Latency']}
                />
                <Bar dataKey="ms" fill="#3B82F6" radius={[0, 4, 4, 0]} barSize={20}>
                  <LabelList dataKey="ms" position="right" fill="#9CA3AF" fontSize={12} formatter={formatLatency} />
                </Bar>
              </BarChart>
          </div>
        </div>

        {/* Risk Distribution */}
        <div className="glass-card p-6">
          <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-red-400" />
            Threat Level Distribution
          </h3>
          <div className="h-72 flex justify-center items-center overflow-hidden">
              <PieChart width={400} height={280}>
                <Pie
                  data={riskDistData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={90}
                  paddingAngle={5}
                  dataKey="value"
                  stroke="none"
                >
                  {riskDistData.map((_entry: any, index: number) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <RechartsTooltip 
                  contentStyle={{backgroundColor: '#151C2C', borderColor: '#374151', borderRadius: '8px'}}
                />
                <Legend verticalAlign="bottom" height={36} wrapperStyle={{ color: '#9CA3AF' }} />
              </PieChart>
          </div>
        </div>
      </div>
      
      {/* Charts Row 2 */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
            <Users className="w-5 h-5 text-blue-400" />
            Scam Type Vectors
          </h3>
          <div className="h-72 flex justify-center items-center overflow-hidden">
              <PieChart width={400} height={280}>
                <Pie
                  data={scamTypeData}
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  dataKey="value"
                  stroke="none"
                >
                  {scamTypeData.map((_entry: any, index: number) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <RechartsTooltip 
                  contentStyle={{backgroundColor: '#151C2C', borderColor: '#374151', borderRadius: '8px'}}
                />
                <Legend verticalAlign="bottom" height={36} />
              </PieChart>
          </div>
        </div>
        
        <div className="glass-card p-6 flex flex-col justify-center items-center text-center">
           <h3 className="text-lg font-semibold text-white mb-2">Memory Agent Hits</h3>
           <div className="text-6xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-600 mb-4">
             {memory_hits}
           </div>
           <p className="text-gray-400 max-w-sm">
             Persistent threats recognized from historical patterns, entirely bypassing expensive LLM re-evaluation.
           </p>
        </div>
      </div>
    </div>
  );
}
