import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Activity, Target, ShieldCheck, BarChart3 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

type Interval = { lower: number; upper: number };
type Results = {
  hypotheses: { H0: string; H1: string };
  group_stats: {
    ad: { n: number; conversions: number; rate: number };
    psa: { n: number; conversions: number; rate: number };
  };
  lift: { absolute: number; relative_percent: number };
  statistical_tests: {
    z_test_pooled: { z: number; p_value: number };
    chi_square: { chi2: number; p_value: number; df: number };
  };
  confidence_intervals: {
    absolute_diff: Interval;
    relative_lift: Interval;
    wilson_ad: number[];
    wilson_psa: number[];
  };
  effect_size: { cohens_h: number; interpretation: string };
  power_analysis: {
    post_hoc_power: number;
    mde_cohens_h: number;
    sample_size_per_group_80_power: number;
    interpretation: string;
  };
  srm_check: {
    status: string;
    reason: string;
    observed_allocation: { ad: number; psa: number };
  };
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const pct = (n: number) => (n*100).toFixed(3)+'%';
const pp = (n: number) => (n*100).toFixed(3)+' pp';
const tooltip = {backgroundColor:'#0f172a',border:'1px solid #334155',color:'#f8fafc'};

export default function StatisticalIntelligence() {
  const [data,setData] = useState<Results|null>(null);
  const [error,setError] = useState('');
  const [attempt,setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setError('');
    fetch('/api/ab-testing/results',{signal:controller.signal})
      .then(r => {
        if(!r.ok) throw new Error('HTTP '+r.status);
        return r.json();
      })
      .then(setData)
      .catch(e => {
        if(!controller.signal.aborted) setError(String(e));
      });
    return () => controller.abort();
  },[attempt]);

  if(error) return <div className="p-6 text-red-400">
    {error}
    <button onClick={()=>setAttempt(x=>x+1)} className="ml-4 rounded-lg bg-slate-800 px-4 py-2 text-white">Retry</button>
  </div>;

  if(!data) return <div className="p-6 text-slate-300">Loading statistical intelligence...</div>;

  const d = data;
  const ci = d.confidence_intervals;
  const z = d.statistical_tests.z_test_pooled;
  const chi = d.statistical_tests.chi_square;
  const groups = [
    {name:'Advertisement',rate:d.group_stats.ad.rate*100,users:d.group_stats.ad.n,conversions:d.group_stats.ad.conversions,interval:ci.wilson_ad},
    {name:'PSA control',rate:d.group_stats.psa.rate*100,users:d.group_stats.psa.n,conversions:d.group_stats.psa.conversions,interval:ci.wilson_psa}
  ];

  const cards = [
    {label:'Pooled Z-statistic',value:z.z.toFixed(3),Icon:Activity},
    {label:'P-value',value:z.p_value.toExponential(3),Icon:Target},
    {label:'Absolute difference',value:pp(d.lift.absolute),Icon:BarChart3},
    {label:"Cohen's h",value:d.effect_size.cohens_h.toFixed(4),Icon:ShieldCheck}
  ];

  return (
    <motion.section initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs font-semibold tracking-widest">EVIDENCE-BASED DECISION MAKING</p>
        <h1 className="text-3xl font-bold mt-2">Statistical Intelligence</h1>
        <p className="text-slate-400 mt-2">Hypothesis testing, confidence intervals, effect sizes and experiment reliability.</p>
      </header>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {cards.map(({label,value,Icon},i)=>
          <motion.article key={label} className={panel}
            initial={{opacity:0,y:15}} animate={{opacity:1,y:0}}
            transition={{delay:i*0.08}} whileHover={{y:-4}}>
            <Icon className="text-emerald-400 mb-4"/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-2xl font-bold mt-2">{value}</p>
          </motion.article>
        )}
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-4">Hypothesis Testing</h2>
        <div className="grid md:grid-cols-2 gap-4">
          <div className="rounded-xl bg-slate-950 p-5">
            <p className="text-slate-400 text-sm">Null hypothesis</p>
            <p className="text-xl font-semibold mt-2">{d.hypotheses.H0}</p>
            <p className="text-sm text-slate-400 mt-2">No difference in conversion probabilities.</p>
          </div>
          <div className="rounded-xl bg-slate-950 p-5">
            <p className="text-slate-400 text-sm">Alternative hypothesis</p>
            <p className="text-xl font-semibold mt-2">{d.hypotheses.H1}</p>
            <p className="text-sm text-slate-400 mt-2">Conversion probabilities differ.</p>
          </div>
        </div>
        <div className="mt-5 rounded-xl border border-emerald-800 bg-slate-950 p-5">
          <h3 className="font-semibold text-emerald-400">
            {z.p_value<0.05?'Reject the null hypothesis':'Fail to reject the null hypothesis'}
          </h3>
          <p className="text-slate-300 mt-2">Decision at a 5% significance level, conditional on the statistical test assumptions.</p>
        </div>
      </article>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Conversion Rate Comparison</h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={groups}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis stroke="#94a3b8" unit="%"/>
              <Tooltip contentStyle={tooltip}/>
              <Bar dataKey="rate" name="Conversion rate (%)" fill="#34d399" radius={[8,8,0,0]}/>
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Statistical Test Results</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-slate-400">
                <tr>
                  <th className="py-3">Test</th>
                  <th>Statistic</th>
                  <th>P-value</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-t border-slate-700">
                  <td className="py-4">Pooled Z-test</td>
                  <td>{z.z.toFixed(3)}</td>
                  <td>{z.p_value.toExponential(3)}</td>
                </tr>
                <tr className="border-t border-slate-700">
                  <td className="py-4">Chi-square</td>
                  <td>{chi.chi2.toFixed(3)}</td>
                  <td>{chi.p_value.toExponential(3)}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p className="text-sm text-slate-400 mt-5">Chi-square degrees of freedom: {chi.df}. Both tests evaluate the same observed group difference.</p>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-5">95% Confidence Intervals</h2>
        <div className="grid md:grid-cols-2 gap-5">
          {[
            {label:'Absolute conversion difference',estimate:pp(d.lift.absolute),range:pp(ci.absolute_diff.lower)+' to '+pp(ci.absolute_diff.upper)},
            {label:'Relative conversion lift',estimate:d.lift.relative_percent.toFixed(2)+'%',range:pct(ci.relative_lift.lower)+' to '+pct(ci.relative_lift.upper)}
          ].map(x=>
            <div key={x.label} className="rounded-xl bg-slate-950 border border-slate-800 p-5">
              <p className="text-sm text-slate-400">{x.label}</p>
              <p className="text-3xl font-bold text-emerald-400 mt-3">{x.estimate}</p>
              <div className="h-2 rounded-full bg-emerald-700 my-5"/>
              <p className="text-sm text-slate-300">{x.range}</p>
            </div>
          )}
        </div>

        <div className="overflow-x-auto mt-6">
          <table className="w-full text-left text-sm">
            <thead className="text-slate-400">
              <tr>
                <th className="py-3">Group</th>
                <th>Users</th>
                <th>Conversions</th>
                <th>Rate</th>
                <th>Wilson 95% CI</th>
              </tr>
            </thead>
            <tbody>
              {groups.map(g=>
                <tr key={g.name} className="border-t border-slate-700">
                  <td className="py-4">{g.name}</td>
                  <td>{g.users.toLocaleString()}</td>
                  <td>{g.conversions.toLocaleString()}</td>
                  <td>{g.rate.toFixed(3)}%</td>
                  <td>{pct(g.interval[0])} - {pct(g.interval[1])}</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </article>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-xl font-semibold mb-4">Practical Significance</h2>
          <p className="text-4xl font-bold text-emerald-400">{d.effect_size.cohens_h.toFixed(4)}</p>
          <p className="mt-2 text-slate-300">Cohen's h: {d.effect_size.interpretation} effect</p>
          <p className="mt-5 text-slate-400">Statistical significance does not automatically imply a large business impact. Evaluate campaign economics before rollout.</p>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-4">Statistical Power</h2>
          <p className="text-sm text-slate-400">Estimated sample size per group at 80% power</p>
          <p className="text-4xl font-bold mt-3">{Math.ceil(d.power_analysis.sample_size_per_group_80_power).toLocaleString()}</p>
          <p className="text-slate-400 text-sm mt-4">MDE on Cohen's h scale: {d.power_analysis.mde_cohens_h.toFixed(5)}</p>
          <p className="text-slate-400 text-sm mt-3">{d.power_analysis.interpretation}</p>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold text-amber-400 mb-4">Sample Ratio Mismatch (SRM)</h2>
        <p className="text-lg font-semibold">{d.srm_check.status}</p>
        <div className="flex h-5 rounded-full overflow-hidden mt-5">
          <div className="bg-emerald-500" style={{width:(d.srm_check.observed_allocation.ad*100)+'%'}}/>
          <div className="bg-sky-500" style={{width:(d.srm_check.observed_allocation.psa*100)+'%'}}/>
        </div>
        <div className="flex justify-between text-sm text-slate-300 mt-3">
          <span>Ad: {pct(d.srm_check.observed_allocation.ad)}</span>
          <span>PSA: {pct(d.srm_check.observed_allocation.psa)}</span>
        </div>
        <p className="text-amber-300 mt-5">{d.srm_check.reason}</p>
        <p className="text-slate-400 mt-3">Observed allocation alone cannot establish whether the experiment passed an SRM check.</p>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-4">Business Decision and Guardrails</h2>
        <div className="space-y-3 text-sm text-slate-300">
          <p>The advertisement group has a higher observed conversion rate.</p>
          <p>The standardized effect size is small despite strong statistical evidence.</p>
          <p>Verify intended allocation, randomization and experiment integrity before causal interpretation or rollout.</p>
          <p>Advertisement exposure is a post-treatment variable and should not be interpreted as an independent causal driver.</p>
          <p>Use prospective power calculations when designing future experiments.</p>
        </div>
      </article>
    </motion.section>
  );
}
