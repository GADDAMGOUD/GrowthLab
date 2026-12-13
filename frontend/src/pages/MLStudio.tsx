import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Brain, Target, Activity, Award } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';

type Model = {
  model: string;
  cv_pr_auc_mean: number;
  cv_pr_auc_std: number;
  cv_roc_auc_mean: number;
};

type Comparison = {
  comparison: Model[];
  best_model: string;
};

type Metrics = {
  best_model: string;
  threshold: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  roc_auc: number;
  pr_auc: number;
  brier_score_before_calibration: number;
  brier_score_after_calibration: number;
  confusion_matrix: number[][];
  evaluation_limitation: string;
  threshold_objective: string;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const tooltip = { backgroundColor: '#0f172a', border: '1px solid #334155', color: '#f8fafc' };

async function load<T>(path: string): Promise<T> {
  const r = await fetch(path);
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return r.json();
}

export default function MLStudio() {
  const [comparison, setComparison] = useState<Comparison | null>(null);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [waterfall, setWaterfall] = useState(0);

  useEffect(() => {
    let active = true;
    setError('');
    Promise.all([
      load<Comparison>('/api/ml/models/comparison'),
      load<Metrics>('/shap/final_metrics.json')
    ]).then(([c,m]) => {
      if (active) {
        setComparison(c);
        setMetrics(m);
      }
    }).catch(e => {
      if (active) setError(String(e));
    });
    return () => { active = false; };
  }, [attempt]);

  if (error) return <div className="p-6 text-red-300">
    <p>{error}</p>
    <button className="mt-3 bg-slate-700 rounded px-4 py-2"
      onClick={() => setAttempt(x => x + 1)}>Retry</button>
  </div>;

  if (!comparison || !metrics) return <div className="p-6">Loading ML Studio...</div>;

  const m = metrics;
  const pct = (v: number) => (v * 100).toFixed(2) + '%';
  const cards = [
    { label: 'Holdout accuracy', value: pct(m.accuracy), Icon: Target },
    { label: 'Holdout ROC-AUC', value: pct(m.roc_auc), Icon: Activity },
    { label: 'Holdout average precision', value: m.pr_auc.toFixed(4), Icon: Award },
    { label: 'Holdout F1-score', value: m.f1.toFixed(4), Icon: Brain }
  ];

  const models = [...comparison.comparison].sort(
    (a,b) => b.cv_pr_auc_mean - a.cv_pr_auc_mean
  );

  const calibration = [
    { name: 'Before calibration', score: m.brier_score_before_calibration },
    { name: 'After calibration', score: m.brier_score_after_calibration }
  ];

  return (
    <motion.section initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">MACHINE LEARNING INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">ML Studio</h1>
        <p className="text-slate-400 mt-2">Model benchmarking, calibration and explainable machine learning.</p>
      </header>

      <article className="rounded-2xl border border-emerald-700 bg-slate-900 p-6">
        <div className="flex items-center gap-4">
          <Brain size={42} className="text-emerald-400"/>
          <div>
            <p className="text-emerald-400 text-sm">SELECTED MODEL</p>
            <h2 className="text-2xl font-bold mt-1">{m.best_model}</h2>
            <p className="text-slate-400 mt-2">Selected using five-fold cross-validation average precision.</p>
          </div>
        </div>
      </article>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {cards.map(({label,value,Icon},i) =>
          <motion.article key={label} className={panel}
            initial={{opacity:0,y:15}} animate={{opacity:1,y:0}}
            transition={{delay:i*0.08}} whileHover={{y:-4}}>
            <Icon className="text-emerald-400 mb-4" size={24}/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-3xl font-bold mt-2">{value}</p>
          </motion.article>
        )}
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-2">Model Performance Leaderboard</h2>
        <p className="text-slate-400 text-sm mb-5">Five-fold cross-validation comparison</p>
        <ResponsiveContainer width="100%" height={330}>
          <BarChart data={models} layout="vertical">
            <CartesianGrid stroke="#1e293b" horizontal={false}/>
            <XAxis type="number" domain={[0,1]} stroke="#94a3b8"/>
            <YAxis type="category" dataKey="model" width={125} stroke="#94a3b8"/>
            <Tooltip contentStyle={tooltip}/>
            <Legend/>
            <Bar dataKey="cv_pr_auc_mean" name="Average precision" fill="#34d399" radius={[0,6,6,0]}/>
            <Bar dataKey="cv_roc_auc_mean" name="ROC-AUC" fill="#38bdf8" radius={[0,6,6,0]}/>
          </BarChart>
        </ResponsiveContainer>

        <div className="overflow-x-auto mt-5">
          <table className="w-full text-sm text-left">
            <thead className="text-slate-400 border-b border-slate-700">
              <tr>
                <th className="p-3">Model</th>
                <th className="p-3">CV Avg. Precision</th>
                <th className="p-3">CV Std. Dev.</th>
                <th className="p-3">CV ROC-AUC</th>
              </tr>
            </thead>
            <tbody>
              {models.map(row =>
                <tr key={row.model} className="border-b border-slate-800">
                  <td className={'p-3 font-medium ' + (row.model === comparison.best_model ? 'text-emerald-400' : '')}>{row.model}</td>
                  <td className="p-3">{row.cv_pr_auc_mean.toFixed(4)}</td>
                  <td className="p-3">{row.cv_pr_auc_std.toFixed(4)}</td>
                  <td className="p-3">{row.cv_roc_auc_mean.toFixed(4)}</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </article>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Classification Performance</h2>
          <div className="grid grid-cols-2 gap-4">
            {[
              ['Precision',pct(m.precision)],
              ['Recall',pct(m.recall)],
              ['F1-score',m.f1.toFixed(4)],
              ['Decision threshold',pct(m.threshold)]
            ].map(([label,value]) =>
              <div key={label} className="rounded-xl bg-slate-950 p-4">
                <p className="text-sm text-slate-400">{label}</p>
                <p className="text-2xl font-bold mt-2">{value}</p>
              </div>
            )}
          </div>

          <h3 className="font-semibold mt-6 mb-4">Confusion Matrix</h3>
          <p className="text-xs text-slate-400 mb-3">Rows: actual class. Columns: predicted class.</p>
          <div className="grid grid-cols-2 gap-3">
            {[
              ['True negatives',m.confusion_matrix[0][0],true],
              ['False positives',m.confusion_matrix[0][1],false],
              ['False negatives',m.confusion_matrix[1][0],false],
              ['True positives',m.confusion_matrix[1][1],true]
            ].map(([label,value,correct]) =>
              <div key={String(label)}
                className={'rounded-xl p-5 text-center ' + (correct ? 'bg-emerald-900' : 'bg-slate-800')}>
                <p className="text-3xl font-bold">{value}</p>
                <p className="text-xs mt-2 text-slate-300">{label}</p>
              </div>
            )}
          </div>
          <p className="text-xs text-slate-400 mt-4">Threshold objective: {m.threshold_objective}</p>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-2">Probability Calibration</h2>
          <p className="text-sm text-slate-400 mb-5">Brier score: lower is better</p>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={calibration}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis stroke="#94a3b8"/>
              <Tooltip contentStyle={tooltip}/>
              <Bar dataKey="score" name="Brier score" fill="#34d399" radius={[8,8,0,0]}/>
            </BarChart>
          </ResponsiveContainer>
          <p className="text-emerald-400 text-lg font-semibold mt-4">
            {((1-m.brier_score_after_calibration/m.brier_score_before_calibration)*100).toFixed(2)}% reduction in Brier score
          </p>
          <p className="text-slate-400 text-sm mt-2">Sigmoid calibration improved probability accuracy on the evaluated holdout.</p>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-2">Explainable AI - Global Feature Importance</h2>
        <p className="text-slate-400 text-sm mb-5">Validated SHAP explanations for the uncalibrated Logistic Regression base model.</p>
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
          <div>
            <h3 className="font-semibold mb-3">Mean Absolute SHAP Values</h3>
            <img src="/shap/shap_bar.png" alt="Global SHAP feature importance" loading="lazy"
              className="w-full rounded-xl bg-white"/>
          </div>
          <div>
            <h3 className="font-semibold mb-3">SHAP Beeswarm</h3>
            <img src="/shap/shap_summary.png" alt="SHAP beeswarm feature effects" loading="lazy"
              className="w-full rounded-xl bg-white"/>
          </div>
        </div>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-2">Individual Prediction Explanations</h2>
        <p className="text-slate-400 text-sm mb-5">Explore five saved holdout examples.</p>
        <div className="flex flex-wrap gap-3 mb-5">
          {[0,1,2,3,4].map(i =>
            <button key={i} onClick={() => setWaterfall(i)}
              className={'rounded-lg px-4 py-2 font-medium ' + (waterfall===i ? 'bg-emerald-600' : 'bg-slate-800 hover:bg-slate-700')}>
              Example {i+1}
            </button>
          )}
        </div>
        <motion.img key={waterfall} initial={{opacity:0}} animate={{opacity:1}}
          src={'/shap/shap_waterfall_'+waterfall+'.png'}
          alt={'SHAP waterfall explanation for example '+(waterfall+1)}
          className="w-full max-w-4xl mx-auto rounded-xl bg-white"/>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold text-amber-400 mb-4">Model Reliability and Limitations</h2>
        <div className="space-y-3 text-sm text-slate-300">
          <p>{m.evaluation_limitation}</p>
          <p>Accuracy alone is insufficient because the response dataset is imbalanced. Average precision was used for model selection.</p>
          <p>SHAP explains the base model on the log-odds scale, not calibrated probabilities.</p>
          <p>Response propensity is predictive, not causal uplift. Temporal feature availability requires verification before production use.</p>
          <p>Holdout metrics and SHAP plots are saved validation artifacts. Model comparison is retrieved from the live API.</p>
        </div>
      </article>
    </motion.section>
  );
}
