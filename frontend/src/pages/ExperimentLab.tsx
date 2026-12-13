import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Users, Target, TrendingUp, Activity, Calculator } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell } from 'recharts';

type Group = { n: number; conversions: number; rate: number };
type Experiment = {
  group_stats: { ad: Group; psa: Group };
  lift: { absolute: number; relative_percent: number };
  statistical_tests: { z_test_pooled: { z: number; p_value: number } };
  confidence_intervals: { absolute_diff: { lower: number; upper: number } };
  effect_size: { cohens_h: number; interpretation: string };
  srm_check: { status: string; reason: string };
};
type PowerResult = {
  sample_size_per_group: number;
  total_sample_size: number;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';

export default function ExperimentLab() {
  const [data, setData] = useState<Experiment | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [baseline, setBaseline] = useState(2);
  const [mde, setMde] = useState(20);
  const [power, setPower] = useState(80);
  const [alpha, setAlpha] = useState(5);
  const [result, setResult] = useState<PowerResult | null>(null);
  const [calcError, setCalcError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    setError('');
    fetch('/api/ab-testing/results', { signal: controller.signal })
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

  async function calculate() {
    setCalcError('');
    setResult(null);
    if (baseline <= 0 || baseline >= 100 || mde <= 0 ||
        baseline * (1 + mde / 100) >= 100 ||
        power <= 0 || power >= 100 || alpha <= 0 || alpha >= 100) {
      setCalcError('Please enter valid experiment assumptions.');
      return;
    }
    setLoading(true);
    try {
      const params = new URLSearchParams({
        baseline_rate: String(baseline / 100),
        mde_percent: String(mde),
        alpha: String(alpha / 100),
        power: String(power / 100),
        ratio: '1'
      });
      const r = await fetch('/api/ab-testing/power-calculator?' + params);
      if (!r.ok) throw new Error('Calculation failed: HTTP ' + r.status);
      setResult(await r.json());
    } catch (e) {
      setCalcError(String(e));
    } finally {
      setLoading(false);
    }
  }

  if (error) return <div className="p-6 text-red-300">
    <p>{error}</p>
    <button className="mt-3 bg-slate-700 px-4 py-2 rounded"
      onClick={() => setAttempt(x => x + 1)}>Retry</button>
  </div>;

  if (!data) return <div className="p-6">Loading experiment results...</div>;

  const { ad, psa } = data.group_stats;
  const test = data.statistical_tests.z_test_pooled;
  const ci = data.confidence_intervals.absolute_diff;
  const metrics = [
    { label: 'Total participants', value: (ad.n + psa.n).toLocaleString(), Icon: Users },
    { label: 'PSA conversion', value: (psa.rate * 100).toFixed(2) + '%', Icon: Target },
    { label: 'Ad conversion', value: (ad.rate * 100).toFixed(2) + '%', Icon: Activity },
    { label: 'Observed relative lift', value: '+' + data.lift.relative_percent.toFixed(2) + '%', Icon: TrendingUp }
  ];
  const chart = [
    { name: 'PSA', rate: psa.rate * 100 },
    { name: 'Advertisement', rate: ad.rate * 100 }
  ];

  return (
    <motion.section initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">EXPERIMENT INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">Experiment Lab</h1>
        <p className="text-slate-400 mt-2">Measure campaign performance and design future experiments.</p>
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
          <h2 className="text-xl font-semibold">Conversion Comparison</h2>
          <p className="text-slate-400 text-sm mb-5">Observed conversion rate by group</p>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chart}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis unit="%" stroke="#94a3b8"/>
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #334155' }}/>
              <Bar dataKey="rate" name="Conversion %" radius={[8,8,0,0]}>
                <Cell fill="#34d399"/>
                <Cell fill="#38bdf8"/>
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Statistical Evidence</h2>
          <div className="space-y-5">
            <div>
              <p className="text-slate-400 text-sm">Pooled Z-test p-value</p>
              <p className="text-2xl font-bold text-emerald-400">{test.p_value.toExponential(3)}</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">Z-statistic</p>
              <p className="text-xl font-semibold">{test.z.toFixed(3)}</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">95% confidence interval for absolute difference</p>
              <p className="text-xl font-semibold">{(ci.lower * 100).toFixed(3)} to {(ci.upper * 100).toFixed(3)} pp</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">Cohen's h effect size</p>
              <p className="text-xl font-semibold">{data.effect_size.cohens_h.toFixed(4)} ({data.effect_size.interpretation})</p>
            </div>
            <p className="text-emerald-400">Statistical significance at 5%: {test.p_value < 0.05 ? 'Yes' : 'No'}</p>
          </div>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold flex items-center gap-3">
          <Calculator className="text-emerald-400"/>
          Experiment Sample Size Calculator
        </h2>
        <p className="text-slate-400 text-sm mt-2 mb-6">Plan a future two-group experiment with equal allocation.</p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <fieldset disabled={loading} className="space-y-4">
            {[
              { label: 'Baseline conversion (%)', value: baseline, setter: setBaseline },
              { label: 'Relative improvement / MDE (%)', value: mde, setter: setMde },
              { label: 'Statistical power (%)', value: power, setter: setPower },
              { label: 'Significance level (%)', value: alpha, setter: setAlpha }
            ].map(f =>
              <label key={f.label} className="block">
                <span className="text-sm text-slate-300">{f.label}</span>
                <input type="number" step="any" value={f.value}
                  onChange={e => { f.setter(Number(e.target.value)); setResult(null); }}
                  className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3"/>
              </label>
            )}
            <button onClick={calculate} disabled={loading}
              className="w-full rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 py-3 font-semibold">
              {loading ? 'Calculating...' : 'Calculate Sample Size'}
            </button>
            {calcError && <p role="alert" className="text-red-400">{calcError}</p>}
          </fieldset>

          <div className="rounded-xl bg-slate-950 border border-slate-800 p-6 space-y-6">
            <div>
              <p className="text-slate-400 text-sm">Target conversion rate</p>
              <p className="text-3xl font-bold text-emerald-400">{(baseline * (1 + mde / 100)).toFixed(2)}%</p>
            </div>
            {result ? <>
              <div>
                <p className="text-slate-400 text-sm">Required participants per group</p>
                <p className="text-3xl font-bold">{Math.ceil(result.sample_size_per_group).toLocaleString()}</p>
              </div>
              <div>
                <p className="text-slate-400 text-sm">Total participants (equal groups)</p>
                <p className="text-3xl font-bold text-sky-400">{(2 * Math.ceil(result.sample_size_per_group)).toLocaleString()}</p>
              </div>
            </> : <p className="text-slate-400">Enter your assumptions and calculate the required sample size.</p>}
            <p className="text-xs text-slate-500">Prospective power calculation. Results depend on experiment design assumptions.</p>
          </div>
        </div>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold text-amber-400 mb-3">Experiment Guardrails</h2>
        <p>Sample ratio mismatch status: {data.srm_check.status}</p>
        <p className="text-slate-400 mt-2">{data.srm_check.reason}</p>
        <p className="text-slate-400 mt-2">Verify randomization and intended allocation before rollout. Statistical significance alone does not establish causality or business value.</p>
      </article>
    </motion.section>
  );
}
