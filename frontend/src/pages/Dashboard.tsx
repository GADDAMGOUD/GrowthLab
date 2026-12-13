import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Users, Target, TrendingUp, Activity } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, CartesianGrid } from 'recharts';

type Group = { n: number; conversions: number; rate: number };
type Experiment = {
  group_stats: { ad: Group; psa: Group };
  lift: { absolute: number; relative_percent: number };
  srm_check: { status: string };
};
type Segment = { cluster: number; count: number; response_rate: number };
type Model = { model: string; cv_pr_auc_mean: number; cv_roc_auc_mean: number };
type DashboardData = {
  experiment: Experiment;
  segments: Segment[];
  models: Model[];
};

const colors = ['#34d399', '#38bdf8'];
const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const tooltip = { backgroundColor: '#0f172a', border: '1px solid #334155', color: '#f8fafc' };

async function load(path: string) {
  const response = await fetch('/api' + path);
  if (!response.ok) throw new Error('API error: ' + response.status);
  return response.json();
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    setError('');
    Promise.all([
      load('/ab-testing/results'),
      load('/customers/segments'),
      load('/ml/models/comparison')
    ]).then(([experiment, customers, ml]) => {
      if (active) setData({
        experiment,
        segments: customers.segments,
        models: ml.comparison
      });
    }).catch(e => {
      if (active) setError(String(e));
    });
    return () => { active = false; };
  }, [attempt]);

  if (error) return <div className="p-8 text-red-300">
    <p>{error}</p>
    <button className="mt-4 rounded bg-slate-700 px-4 py-2"
      onClick={() => setAttempt(x => x + 1)}>Retry</button>
  </div>;

  if (!data) return <div className="p-8 text-slate-300">Loading live analytics...</div>;

  const { experiment, segments, models } = data;
  const { ad, psa } = experiment.group_stats;
  const best = models[0];

  const metrics = [
    { label: 'Experiment users', value: (ad.n + psa.n).toLocaleString(), Icon: Users },
    { label: 'Ad conversion rate', value: (ad.rate * 100).toFixed(2) + '%', Icon: Target },
    { label: 'Observed relative lift', value: experiment.lift.relative_percent.toFixed(2) + '%', Icon: TrendingUp },
    { label: 'Best CV ROC-AUC', value: (best.cv_roc_auc_mean * 100).toFixed(2) + '%', Icon: Activity }
  ];

  const conversion = [
    { name: 'PSA', rate: Number((psa.rate * 100).toFixed(3)) },
    { name: 'Advertisement', rate: Number((ad.rate * 100).toFixed(3)) }
  ];

  const customers = segments.map(s => ({
    name: 'Cluster ' + s.cluster,
    value: s.count
  }));

  return (
    <motion.section initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="p-6 space-y-6 text-slate-100">

      <header className="flex flex-wrap justify-between items-center gap-4">
        <div>
          <p className="text-emerald-400 text-xs font-semibold tracking-widest">GROWTHLAB INTELLIGENCE</p>
          <h1 className="text-3xl font-bold mt-2">Executive Dashboard</h1>
          <p className="text-slate-400 mt-2">Experiment performance and customer intelligence</p>
        </div>
        <span className="rounded-full bg-emerald-500/10 text-emerald-400 px-4 py-2 text-sm">
          Live API connected
        </span>
      </header>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {metrics.map(({ label, value, Icon }, i) => (
          <motion.article key={label}
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
            whileHover={{ y: -4 }}
            className={panel}>
            <Icon className="text-emerald-400 mb-4" size={25}/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-3xl font-bold mt-2">{value}</p>
          </motion.article>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-lg font-semibold">Campaign Conversion</h2>
          <p className="text-sm text-slate-400 mb-5">Observed conversion rates (%)</p>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={conversion}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis stroke="#94a3b8" unit="%"/>
              <Tooltip contentStyle={tooltip} cursor={{ fill: '#1e293b' }}/>
              <Bar dataKey="rate" name="Conversion %" radius={[8,8,0,0]}>
                {conversion.map((_, i) => <Cell key={i} fill={colors[i]}/>)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className={panel}>
          <h2 className="text-lg font-semibold">Customer Segmentation</h2>
          <p className="text-sm text-slate-400">K-Means customer distribution</p>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={customers} dataKey="value" nameKey="name"
                innerRadius={65} outerRadius={95} paddingAngle={4}>
                {customers.map((_, i) => <Cell key={i} fill={colors[i % colors.length]}/>)}
              </Pie>
              <Tooltip contentStyle={tooltip}/>
            </PieChart>
          </ResponsiveContainer>
          <div className="flex flex-wrap justify-center gap-5">
            {customers.map((s,i) => <span key={s.name} className="text-sm">
              <span style={{ color: colors[i % colors.length] }}>● </span>
              {s.name}: {s.value.toLocaleString()}
            </span>)}
          </div>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-lg font-semibold">Machine Learning Leaderboard</h2>
        <p className="text-sm text-slate-400 mb-5">Five-fold cross-validation average precision</p>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={models} layout="vertical" margin={{ left: 30, right: 20 }}>
            <CartesianGrid stroke="#1e293b" horizontal={false}/>
            <XAxis type="number" domain={[0,1]} stroke="#94a3b8"/>
            <YAxis type="category" dataKey="model" width={130} stroke="#94a3b8"/>
            <Tooltip contentStyle={tooltip} cursor={{ fill: '#1e293b' }}/>
            <Bar dataKey="cv_pr_auc_mean" name="Average precision" radius={[0,6,6,0]}>
              {models.map((_,i) => <Cell key={i} fill={i === 0 ? '#34d399' : '#38bdf8'}/>)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </article>

      <article className={panel}>
        <h2 className="text-lg font-semibold text-emerald-400 mb-4">Business Intelligence</h2>
        <div className="space-y-3 text-slate-300 text-sm">
          <p>Observed advertising conversion lift: {experiment.lift.relative_percent.toFixed(2)}%.</p>
          <p>Absolute conversion difference: {(experiment.lift.absolute * 100).toFixed(3)} percentage points.</p>
          <p>Leading model: {best.model}, selected using cross-validation average precision.</p>
          <p className="text-amber-400">Experiment allocation: {experiment.srm_check.status}. Verify randomization before making causal claims.</p>
          <p>Customer response predictions represent propensity, not causal uplift.</p>
        </div>
      </article>
    </motion.section>
  );
}
