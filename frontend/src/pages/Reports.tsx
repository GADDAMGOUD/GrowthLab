import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { FileText, Download, Printer, TrendingUp, Brain, Users } from 'lucide-react';

type Experiment = {
  group_stats: Record<string,{n:number;conversions:number;rate:number}>;
  lift:{absolute:number;relative_percent:number};
  statistical_tests:{z_test_pooled:{z:number;p_value:number}};
  confidence_intervals:{absolute_diff:{lower:number;upper:number}};
  effect_size:{cohens_h:number;interpretation:string};
  srm_check:{status:string;reason:string};
};

type Segments = {
  silhouette_best:number;
  segments:{cluster:number;count:number;response_rate:number;avg_monetary:number}[];
};

type Models = {
  best_model:string;
  comparison:{model:string;cv_pr_auc_mean:number;cv_roc_auc_mean:number}[];
};

type Metrics = {
  accuracy:number;
  precision:number;
  recall:number;
  f1:number;
  roc_auc:number;
  pr_auc:number;
  threshold:number;
};

type Optimization = {
  budget:number;
  targeted_customers:number;
  campaign_cost:number;
  expected_responses:number;
  expected_net_profit:number;
  simulated_roi_percent:number;
  random_expected_net_profit:number;
  disclaimer:string;
};

type Report = {
  ab:Experiment;
  customers:Segments;
  models:Models;
  metrics:Metrics;
  optimizer:Optimization;
};

type ReportSection = {
  title:string;
  rows:[string,string][];
  insight:string;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const pct = (n:number)=>(n*100).toFixed(2)+'%';
const fmt = (n:number)=>n.toLocaleString(undefined,{maximumFractionDigits:2});

async function load<T>(path:string,options?:RequestInit):Promise<T> {
  const response = await fetch(path,options);
  if(!response.ok) throw new Error(path+' returned HTTP '+response.status);
  return response.json();
}

export default function Reports() {
  const [data,setData] = useState<Report|null>(null);
  const [error,setError] = useState('');
  const [attempt,setAttempt] = useState(0);
  const [selected,setSelected] = useState('All Reports');

  useEffect(()=>{
    let active=true;
    setError('');

    Promise.all([
      load<Experiment>('/api/ab-testing/results'),
      load<Segments>('/api/customers/segments'),
      load<Models>('/api/ml/models/comparison'),
      load<Metrics>('/shap/final_metrics.json'),
      load<Optimization>('/api/optimizer/simulate',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
          budget:2000,
          cost_per_contact:10,
          profit_per_response:100
        })
      })
    ]).then(([ab,customers,models,metrics,optimizer])=>{
      if(active) setData({ab,customers,models,metrics,optimizer});
    }).catch(e=>{
      if(active) setError(String(e));
    });

    return ()=>{active=false};
  },[attempt]);

  if(error) return <div className="p-6 text-red-400">
    {error}
    <button className="ml-4 bg-slate-800 px-4 py-2 rounded-lg"
      onClick={()=>setAttempt(x=>x+1)}>Retry</button>
  </div>;

  if(!data) return <p className="p-6 text-slate-300">Preparing analytical reports...</p>;

  const {ab,customers,models,metrics,optimizer}=data;
  const best=models.comparison.find(m=>m.model===models.best_model);
  const highest=[...customers.segments].sort((a,b)=>b.response_rate-a.response_rate)[0];

  const sections:ReportSection[] = [
    {
      title:'Executive Summary',
      rows:[
        ['Experiment users',fmt(ab.group_stats.ad.n+ab.group_stats.psa.n)],
        ['Observed relative conversion lift',ab.lift.relative_percent.toFixed(2)+'%'],
        ['Customer records',fmt(customers.segments.reduce((s,c)=>s+c.count,0))],
        ['Selected ML model',models.best_model],
        ['Holdout ROC-AUC',pct(metrics.roc_auc)],
        ['Simulated net profit',fmt(optimizer.expected_net_profit)+' units']
      ],
      insight:'GrowthLab combines experimentation, customer segmentation, predictive modeling and hypothetical campaign economics to support marketing decisions.'
    },
    {
      title:'A/B Testing Report',
      rows:[
        ['Advertisement users',fmt(ab.group_stats.ad.n)],
        ['PSA control users',fmt(ab.group_stats.psa.n)],
        ['Advertisement conversion rate',pct(ab.group_stats.ad.rate)],
        ['PSA conversion rate',pct(ab.group_stats.psa.rate)],
        ['Absolute conversion difference',(ab.lift.absolute*100).toFixed(3)+' percentage points'],
        ['Relative conversion lift',ab.lift.relative_percent.toFixed(2)+'%'],
        ['Pooled Z-statistic',ab.statistical_tests.z_test_pooled.z.toFixed(4)],
        ['P-value',ab.statistical_tests.z_test_pooled.p_value.toExponential(4)],
        ['95% absolute difference CI',(ab.confidence_intervals.absolute_diff.lower*100).toFixed(3)+' to '+(ab.confidence_intervals.absolute_diff.upper*100).toFixed(3)+' pp'],
        ["Cohen's h",ab.effect_size.cohens_h.toFixed(4)],
        ['Effect size',ab.effect_size.interpretation],
        ['SRM verification',ab.srm_check.status]
      ],
      insight:'The advertisement group has a higher observed conversion rate. The effect size is small. Verify intended allocation and randomization before causal interpretation or rollout.'
    },
    {
      title:'Customer Analytics Report',
      rows:[
        ['Customer segments',String(customers.segments.length)],
        ['Silhouette score',customers.silhouette_best.toFixed(4)],
        ['Highest observed response segment','Cluster '+highest.cluster],
        ...customers.segments.flatMap(s=>[
          ['Cluster '+s.cluster+' customers',fmt(s.count)] as [string,string],
          ['Cluster '+s.cluster+' response rate',pct(s.response_rate)] as [string,string],
          ['Cluster '+s.cluster+' average spending',fmt(s.avg_monetary)] as [string,string]
        ])
      ],
      insight:'Customer segments reveal descriptive differences in purchase behavior and historical response. Cluster separation is modest, and observed response differences are not causal effects.'
    },
    {
      title:'Machine Learning Report',
      rows:[
        ['Selected model',models.best_model],
        ['Selection metric','Mean cross-validation PR-AUC'],
        ['Selected model CV PR-AUC',best?pct(best.cv_pr_auc_mean):'Unavailable'],
        ['Selected model CV ROC-AUC',best?pct(best.cv_roc_auc_mean):'Unavailable'],
        ['Holdout accuracy',pct(metrics.accuracy)],
        ['Holdout precision',pct(metrics.precision)],
        ['Holdout recall',pct(metrics.recall)],
        ['Holdout F1',pct(metrics.f1)],
        ['Holdout ROC-AUC',pct(metrics.roc_auc)],
        ['Holdout PR-AUC',pct(metrics.pr_auc)],
        ['Decision threshold',pct(metrics.threshold)],
        ['Calibration','Sigmoid']
      ],
      insight:'The model was selected using stratified cross-validation PR-AUC. Holdout metrics come from the saved validated evaluation artifact. The holdout was previously examined during development.'
    },
    {
      title:'Campaign Optimization Report',
      rows:[
        ['Simulation budget',fmt(optimizer.budget)+' units'],
        ['Assumed cost per contact','10 units'],
        ['Assumed contribution per response','100 units'],
        ['Targeted customers',fmt(optimizer.targeted_customers)],
        ['Campaign cost',fmt(optimizer.campaign_cost)+' units'],
        ['Expected responses',fmt(optimizer.expected_responses)],
        ['Expected net profit',fmt(optimizer.expected_net_profit)+' units'],
        ['Simulated ROI',optimizer.simulated_roi_percent.toFixed(2)+'%'],
        ['Random targeting expected net profit',fmt(optimizer.random_expected_net_profit)+' units']
      ],
      insight:'This is a hypothetical scenario using assumed campaign economics and calibrated response probabilities. It does not estimate causal incremental profit or guarantee real-world returns.'
    }
  ];

  const visible=selected==='All Reports'
    ?sections:sections.filter(s=>s.title===selected);

  const limitations=[
    'The two source datasets are independent and are not joined.',
    'Original intended experiment allocation is unknown; SRM remains unverified.',
    'Advertisement exposure is a post-treatment variable.',
    'Model probabilities represent response propensity, not causal uplift.',
    'SHAP explanations describe the uncalibrated base model.',
    'The evaluation holdout was previously examined during development.',
    'Campaign economics use hypothetical costs and contribution assumptions.',
    'Historical data may not generalize to current customer populations.'
  ];

  function downloadCSV() {
    const rows=[
      ['Report','Metric','Value'],
      ...visible.flatMap(s=>[
        ...s.rows.map(([metric,value])=>[s.title,metric,value]),
        [s.title,'Interpretation',s.insight]
      ]),
      ...limitations.map((v,i)=>['Limitations',String(i+1),v])
    ];

    const csv=rows.map(row=>row.map(v=>{
      const safe=/^[=+@-]/.test(v)?"'"+v:v;
      return '"'+safe.replace(/"/g,'""')+'"';
    }).join(',')).join('\r\n');

    const url=URL.createObjectURL(new Blob(['\uFEFF'+csv],{
      type:'text/csv;charset=utf-8;'
    }));

    const a=document.createElement('a');
    a.href=url;
    a.download='GrowthLab-Report.csv';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }

  function printReport() {
    window.print();
  }

  return (
    <motion.section id="growthlab-report"
      initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <style>{`
        @media print {
          body { background:white !important; }
          body * { visibility:hidden !important; }
          #growthlab-report, #growthlab-report * { visibility:visible !important; }
          #growthlab-report {
            position:absolute !important;
            top:0 !important;
            left:0 !important;
            width:100% !important;
            padding:12px !important;
            transform:none !important;
            background:white !important;
          }
          #growthlab-report * {
            color:#111827 !important;
            background:white !important;
            border-color:#d1d5db !important;
            box-shadow:none !important;
          }
          #growthlab-report .no-print,
          #growthlab-report .no-print * {
            display:none !important;
          }
          #growthlab-report tr { break-inside:avoid; }
          #growthlab-report h2 { break-after:avoid; }
        }
      `}</style>

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">BUSINESS INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">GrowthLab Reports</h1>
        <p className="text-slate-400 mt-2">
          Analytical findings, model evaluation and campaign decision support.
        </p>
        <p className="text-xs text-slate-400 mt-3">
          Report date: {new Date().toLocaleDateString()}
        </p>
      </header>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 no-print">
        {[
          {label:'Observed conversion lift',value:ab.lift.relative_percent.toFixed(2)+'%',Icon:TrendingUp},
          {label:'Customer segments',value:String(customers.segments.length),Icon:Users},
          {label:'Holdout ROC-AUC',value:pct(metrics.roc_auc),Icon:Brain},
          {label:'Demo / Simulated ROI',value:optimizer.simulated_roi_percent.toFixed(2)+'%',Icon:FileText}
        ].map(({label,value,Icon})=>
          <motion.article key={label} className={panel} whileHover={{y:-4}}>
            <Icon className="text-emerald-400 mb-3"/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-3xl font-bold mt-2">{value}</p>
          </motion.article>
        )}
      </div>

      <article className={panel+' no-print'}>
        <div className="flex flex-wrap gap-4 items-end">
          <label className="flex-1 min-w-0">
            <span className="text-sm text-slate-400">Select report</span>
            <select value={selected} onChange={e=>setSelected(e.target.value)}
              className="w-full rounded-lg bg-slate-950 border border-slate-700 p-3 mt-2">
              {['All Reports',...sections.map(s=>s.title)].map(s=>
                <option key={s}>{s}</option>
              )}
            </select>
          </label>
          <button onClick={downloadCSV}
            className="flex items-center gap-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 px-5 py-3 font-semibold">
            <Download size={18}/> Download CSV
          </button>
          <button onClick={printReport}
            className="flex items-center gap-2 rounded-lg bg-slate-800 hover:bg-slate-700 px-5 py-3 font-semibold">
            <Printer size={18}/> Print / Save PDF
          </button>
        </div>
      </article>

      {visible.map(section=>
        <motion.article key={section.title} className={panel}
          initial={{opacity:0,y:10}} animate={{opacity:1,y:0}}>
          <h2 className="text-xl font-semibold flex items-center gap-3 mb-5">
            <FileText className="text-emerald-400"/>{section.title}
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-slate-400">
                <tr><th className="py-3">Metric</th><th>Result</th></tr>
              </thead>
              <tbody>
                {section.rows.map(([label,value])=>
                  <tr key={label} className="border-t border-slate-700">
                    <td className="py-3 pr-4 text-slate-300">{label}</td>
                    <td className="font-semibold text-emerald-400">{value}</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
          <div className="rounded-xl bg-slate-950 p-4 mt-5">
            <h3 className="font-semibold mb-2">Business Interpretation</h3>
            <p className="text-sm text-slate-300">{section.insight}</p>
          </div>
        </motion.article>
      )}

      <article className={panel}>
        <h2 className="text-xl font-semibold text-amber-400 mb-4">
          Methodological Limitations
        </h2>
        <ul className="list-disc pl-5 space-y-3 text-sm text-slate-300">
          {limitations.map(v=><li key={v}>{v}</li>)}
        </ul>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-4">Data Sources and Provenance</h2>
        <div className="space-y-3 text-sm text-slate-300">
          <p>Marketing A/B Testing dataset - Kaggle, faviovaz.</p>
          <p>Customer Personality Analysis dataset - Kaggle, imakash3011.</p>
          <p>Experiment, segmentation and model comparison results are retrieved from the GrowthLab API.</p>
          <p>Optimizer data source: {(optimizer as {data_source?: string}).data_source || "Not specified"}</p><p>Holdout evaluation metrics are loaded from the saved validated ML artifact.</p>
          <p>Optimization results are hypothetical. The public demo may use synthetic customer probabilities.</p>
        </div>
      </article>

      <footer className="text-center text-xs text-slate-500 py-4">
        GrowthLab | Turn Experiments into Growth
      </footer>

    </motion.section>
  );
}

