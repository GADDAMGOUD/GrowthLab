import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Users, Layers, Target, Activity } from 'lucide-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

type Segment = {
  cluster: number;
  count: number;
  response_rate: number;
  avg_recency: number;
  avg_frequency: number;
  avg_monetary: number;
  avg_income: number;
  avg_age: number;
};

type CustomerData = {
  optimal_k: number;
  silhouette_best: number;
  segments: Segment[];
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const colors = ['#34d399', '#38bdf8'];
const tooltip = { backgroundColor: '#0f172a', border: '1px solid #334155', color: '#f8fafc' };

export default function CustomerIntelligence() {
  const [data, setData] = useState<CustomerData | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setError('');
    fetch('/api/customers/segments', { signal: controller.signal })
      .then(r => {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(setData)
      .catch(e => {
        if (!controller.signal.aborted) setError(String(e));
      });
    return () => controller.abort();
  }, [attempt]);

  if (error) return <div className="p-6 text-red-300">
    <p>{error}</p>
    <button className="mt-4 bg-slate-700 rounded px-4 py-2"
      onClick={() => setAttempt(x => x + 1)}>Retry</button>
  </div>;

  if (!data) return <div className="p-6">Loading customer intelligence...</div>;

  const total = data.segments.reduce((sum, s) => sum + s.count, 0);
  const best = [...data.segments].sort((a,b) => b.response_rate - a.response_rate)[0];

  const chart = data.segments.map(s => ({
    name: 'Cluster ' + s.cluster,
    customers: s.count,
    response: Number((s.response_rate * 100).toFixed(2)),
    spending: Number(s.avg_monetary.toFixed(2))
  }));

  const metrics = [
    { label: 'Total customers', value: total.toLocaleString(), Icon: Users },
    { label: 'Customer segments', value: String(data.optimal_k), Icon: Layers },
    { label: 'Highest segment response', value: (best.response_rate * 100).toFixed(2) + '%', Icon: Target },
    { label: 'Silhouette score', value: data.silhouette_best.toFixed(3), Icon: Activity }
  ];

  return (
    <motion.section initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">CUSTOMER ANALYTICS</p>
        <h1 className="text-3xl font-bold mt-2">Customer Intelligence</h1>
        <p className="text-slate-400 mt-2">Discover customer behavior and marketing response patterns.</p>
      </header>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {metrics.map(({ label, value, Icon }, i) =>
          <motion.article key={label} className={panel}
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
            whileHover={{ y: -4 }}>
            <Icon className="text-emerald-400 mb-4" size={24}/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-3xl font-bold mt-2">{value}</p>
          </motion.article>
        )}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-xl font-semibold">Customer Distribution</h2>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={chart} dataKey="customers" nameKey="name"
                innerRadius={70} outerRadius={105} paddingAngle={4}>
                {chart.map((_,i) => <Cell key={i} fill={colors[i % colors.length]}/>)}
              </Pie>
              <Tooltip contentStyle={tooltip}/>
            </PieChart>
          </ResponsiveContainer>
          <div className="flex flex-wrap justify-center gap-5">
            {chart.map((s,i) => <span key={s.name} className="text-sm">
              <span style={{color: colors[i % colors.length]}}>● </span>
              {s.name}: {s.customers.toLocaleString()}
            </span>)}
          </div>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Campaign Response by Segment</h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chart}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis unit="%" stroke="#94a3b8"/>
              <Tooltip contentStyle={tooltip}/>
              <Bar dataKey="response" name="Response rate %" radius={[8,8,0,0]}>
                {chart.map((_,i) => <Cell key={i} fill={colors[i % colors.length]}/>)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </article>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {data.segments.map((s,i) =>
          <motion.article key={s.cluster} className={panel} whileHover={{ y: -3 }}>
            <div className="flex justify-between items-center mb-5">
              <h2 className="text-xl font-bold" style={{color: colors[i % colors.length]}}>
                Cluster {s.cluster}
              </h2>
              <span className="text-sm text-slate-400">{(s.count / total * 100).toFixed(1)}% of customers</span>
            </div>

            <div className="grid grid-cols-2 gap-4">
              {[
                ['Customers', s.count.toLocaleString()],
                ['Response rate', (s.response_rate * 100).toFixed(2) + '%'],
                ['Average spending', s.avg_monetary.toFixed(2)],
                ['Average income', s.avg_income.toLocaleString(undefined,{maximumFractionDigits:0})],
                ['Purchase frequency proxy', s.avg_frequency.toFixed(1)],
                ['Average recency (days)', s.avg_recency.toFixed(1)],
                ['Average age', s.avg_age.toFixed(1)]
              ].map(([label,value]) =>
                <div key={label} className="rounded-xl bg-slate-950 p-4 border border-slate-800">
                  <p className="text-xs text-slate-400">{label}</p>
                  <p className="text-xl font-semibold mt-2">{value}</p>
                </div>
              )}
            </div>
          </motion.article>
        )}
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-5">Average Customer Spending</h2>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chart}>
            <CartesianGrid stroke="#1e293b" vertical={false}/>
            <XAxis dataKey="name" stroke="#94a3b8"/>
            <YAxis stroke="#94a3b8"/>
            <Tooltip contentStyle={tooltip}/>
            <Bar dataKey="spending" name="Average spending" radius={[8,8,0,0]}>
              {chart.map((_,i) => <Cell key={i} fill={colors[i % colors.length]}/>)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold text-emerald-400 mb-4">Business Recommendations</h2>
        <div className="space-y-3 text-sm text-slate-300">
          <p>Cluster {best.cluster} has the highest observed campaign response rate of {(best.response_rate * 100).toFixed(2)}%.</p>
          <p>Evaluate targeted offers and retention strategies through controlled future experiments.</p>
          <p className="text-amber-400">The silhouette score indicates modest cluster separation. Segments are descriptive, not causal treatment effects.</p>
          <p>Purchase frequency is a proxy derived from purchase counts and may include overlapping categories.</p>
        </div>
      </article>
    </motion.section>
  );
}
