import { useState } from 'react';
import { motion } from 'framer-motion';
import { User, ShoppingCart, Wallet, Target, Brain, RotateCcw } from 'lucide-react';

const defaults = {
  income: 60000,
  year_birth: 1970,
  education: 'Graduation',
  marital_status: 'Married',
  dt_customer: '2012-01-01',
  kidhome: 0,
  teenhome: 0,
  recency: 20,
  mnt_wines: 300,
  mnt_fruits: 0,
  mnt_meat: 0,
  mnt_fish: 0,
  mnt_sweet: 0,
  mnt_gold: 0,
  num_deals_purchases: 0,
  num_web_purchases: 5,
  num_catalog_purchases: 0,
  num_store_purchases: 6,
  num_web_visits_month: 0,
  accepted_cmp1: 1,
  accepted_cmp2: 0,
  accepted_cmp3: 0,
  accepted_cmp4: 0,
  accepted_cmp5: 0,
  complain: 0
};

type Profile = typeof defaults;
type NumericKey = {
  [K in keyof Profile]: Profile[K] extends number ? K : never
}[keyof Profile];

type Result = {
  response_probability: number;
  predicted_response: number;
  threshold: number;
  model: string;
  calibrated: boolean;
  disclaimer: string;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const input = 'w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-3 mt-2 text-slate-100';

export default function ConversionPredictor() {
  const [profile,setProfile] = useState<Profile>({...defaults});
  const [result,setResult] = useState<Result|null>(null);
  const [loading,setLoading] = useState(false);
  const [error,setError] = useState('');

  function update<K extends keyof Profile>(key:K,value:Profile[K]) {
    setProfile(p=>({...p,[key]:value}));
    setResult(null);
    setError('');
  }

  function reset() {
    setProfile({...defaults});
    setResult(null);
    setError('');
  }

  function numberField(key:NumericKey,label:string,min=0,max?:number,step=1) {
    return (
      <label key={key} className="block">
        <span className="text-sm text-slate-300">{label}</span>
        <input type="number" required min={min} max={max} step={step}
          value={profile[key]}
          onChange={e=>update(key,Number(e.target.value))}
          className={input}/>
      </label>
    );
  }

  async function predict() {
    setLoading(true);
    setError('');
    setResult(null);

    try {
      if(profile.dt_customer > '2014-12-31') {
        throw new Error('Enrollment date must not exceed the historical reference date.');
      }
      if(profile.year_birth > 2014) {
        throw new Error('Birth year must be consistent with the historical dataset.');
      }

      const response = await fetch('/api/predict/response',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(profile)
      });

      if(!response.ok) throw new Error(await response.text());
      setResult(await response.json());
    } catch(e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  }

  const probability = result ? result.response_probability*100 : 0;
  const circumference = 2*Math.PI*75;

  return (
    <motion.section initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">PREDICTIVE CUSTOMER INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">Conversion Predictor</h1>
        <p className="text-slate-400 mt-2">
          Estimate campaign response probability using the validated and calibrated machine learning model.
        </p>
      </header>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 items-start">

        <form className="xl:col-span-2 space-y-5"
          onSubmit={e=>{e.preventDefault();predict();}}>

          <fieldset disabled={loading} className="space-y-5">

            <article className={panel}>
              <h2 className="text-xl font-semibold flex items-center gap-3 mb-5">
                <User className="text-emerald-400"/> Customer Demographics
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {numberField('income','Annual income',0,undefined,0.01)}
                {numberField('year_birth','Birth year',1920,2005)}

                <label>
                  <span className="text-sm text-slate-300">Education</span>
                  <select className={input} value={profile.education}
                    onChange={e=>update('education',e.target.value)}>
                    {['Basic','2n Cycle','Graduation','Master','PhD'].map(v=>
                      <option key={v}>{v}</option>
                    )}
                  </select>
                </label>

                <label>
                  <span className="text-sm text-slate-300">Marital status</span>
                  <select className={input} value={profile.marital_status}
                    onChange={e=>update('marital_status',e.target.value)}>
                    {['Single','Married','Together','Divorced','Widow','Alone','Absurd','YOLO'].map(v=>
                      <option key={v}>{v}</option>
                    )}
                  </select>
                </label>

                {numberField('kidhome','Children at home',0,10)}
                {numberField('teenhome','Teenagers at home',0,10)}

                <label>
                  <span className="text-sm text-slate-300">Customer enrollment date</span>
                  <input type="date" required max="2014-12-31"
                    value={profile.dt_customer}
                    onChange={e=>update('dt_customer',e.target.value)}
                    className={input}/>
                </label>

                {numberField('recency','Days since last purchase')}
              </div>

              <p className="text-xs text-slate-400 mt-4">
                Historical dataset reference year: 2014. Age and tenure are derived using this reference, not today's date.
              </p>
            </article>

            <article className={panel}>
              <h2 className="text-xl font-semibold flex items-center gap-3 mb-5">
                <Wallet className="text-emerald-400"/> Product Spending
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {numberField('mnt_wines','Wine spending')}
                {numberField('mnt_fruits','Fruit spending')}
                {numberField('mnt_meat','Meat spending')}
                {numberField('mnt_fish','Fish spending')}
                {numberField('mnt_sweet','Sweet product spending')}
                {numberField('mnt_gold','Gold product spending')}
              </div>
              <p className="text-xs text-slate-400 mt-4">Use the original dataset monetary units.</p>
            </article>

            <article className={panel}>
              <h2 className="text-xl font-semibold flex items-center gap-3 mb-5">
                <ShoppingCart className="text-emerald-400"/> Purchase Behavior
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {numberField('num_deals_purchases','Deal purchases')}
                {numberField('num_web_purchases','Web purchases')}
                {numberField('num_catalog_purchases','Catalog purchases')}
                {numberField('num_store_purchases','Store purchases')}
                {numberField('num_web_visits_month','Monthly website visits')}
              </div>
            </article>

            <article className={panel}>
              <h2 className="text-xl font-semibold flex items-center gap-3 mb-5">
                <Target className="text-emerald-400"/> Campaign History
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {([
                  ['accepted_cmp1','Accepted campaign 1'],
                  ['accepted_cmp2','Accepted campaign 2'],
                  ['accepted_cmp3','Accepted campaign 3'],
                  ['accepted_cmp4','Accepted campaign 4'],
                  ['accepted_cmp5','Accepted campaign 5'],
                  ['complain','Previous complaint']
                ] as const).map(([key,label])=>
                  <label key={key}
                    className="flex items-center gap-3 rounded-xl border border-slate-700 bg-slate-950 p-4">
                    <input type="checkbox" checked={profile[key]===1}
                      onChange={e=>update(key,e.target.checked?1:0)}
                      className="h-5 w-5 accent-emerald-500"/>
                    <span className="text-sm">{label}</span>
                  </label>
                )}
              </div>
            </article>

            <div className="flex gap-3">
              <button type="submit" disabled={loading}
                className="flex-1 rounded-xl bg-emerald-600 hover:bg-emerald-500 py-4 font-semibold disabled:opacity-50">
                {loading?'Predicting...':'Predict Campaign Response'}
              </button>
              <button type="button" onClick={reset}
                className="rounded-xl bg-slate-800 hover:bg-slate-700 px-5 flex items-center gap-2">
                <RotateCcw size={18}/> Reset
              </button>
            </div>
          </fieldset>

          {error && <p role="alert" className="rounded-xl bg-slate-900 border border-red-800 p-4 text-red-400 break-words">{error}</p>}
        </form>

        <div className="space-y-5 xl:sticky xl:top-6">

          <article className={panel}>
            <h2 className="text-xl font-semibold flex items-center gap-3">
              <Brain className="text-emerald-400"/> Prediction Result
            </h2>

            <div className="flex justify-center my-6">
              <svg viewBox="0 0 200 200" className="w-52 h-52">
                <circle cx="100" cy="100" r="75" fill="none"
                  stroke="#334155" strokeWidth="13"/>
                <motion.circle cx="100" cy="100" r="75" fill="none"
                  stroke="#34d399" strokeWidth="13" strokeLinecap="round"
                  strokeDasharray={circumference}
                  initial={{strokeDashoffset:circumference}}
                  animate={{strokeDashoffset:circumference*(1-probability/100)}}
                  transition={{duration:0.8}}
                  transform="rotate(-90 100 100)"/>
                <text x="100" y="98" textAnchor="middle"
                  fill="#f8fafc" fontSize="30" fontWeight="bold">
                  {result?probability.toFixed(2)+'%':'--'}
                </text>
                <text x="100" y="119" textAnchor="middle"
                  fill="#94a3b8" fontSize="11">Response probability</text>
              </svg>
            </div>

            {result ? <>
              <div className={'rounded-xl p-4 text-center font-semibold '+(result.predicted_response?'bg-emerald-900 text-emerald-300':'bg-slate-800 text-slate-300')}>
                {result.predicted_response?'Predicted Responder':'Predicted Non-Responder'}
              </div>

              <div className="space-y-4 mt-6">
                {[
                  ['Decision threshold',(result.threshold*100).toFixed(2)+'%'],
                  ['Model',result.model],
                  ['Calibrated',result.calibrated?'Yes - Sigmoid':'No']
                ].map(([label,value])=>
                  <div key={label} className="border-b border-slate-800 pb-3">
                    <p className="text-sm text-slate-400">{label}</p>
                    <p className="font-semibold mt-1">{value}</p>
                  </div>
                )}
              </div>

              <p className="text-sm text-slate-400 mt-5">
                {result.predicted_response
                  ? 'The predicted probability meets or exceeds the model decision threshold.'
                  : 'The predicted probability is below the model decision threshold.'}
              </p>

              <p className="text-xs text-amber-300 mt-5">{result.disclaimer}</p>
            </> : <p className="text-center text-slate-400">
              Complete the customer profile and run a prediction.
            </p>}
          </article>

          <article className={panel}>
            <h2 className="text-lg font-semibold mb-4">Model Information</h2>
            <div className="space-y-3 text-sm text-slate-300">
              <p>Validated Logistic Regression model.</p>
              <p>Sigmoid probability calibration.</p>
              <p>Threshold selected using training out-of-fold F1.</p>
              <p>Feature engineering and preprocessing handled by the backend.</p>
            </div>
          </article>

          <article className={panel}>
            <h2 className="text-lg font-semibold text-amber-400 mb-3">Responsible Prediction</h2>
            <div className="space-y-3 text-xs text-slate-300">
              <p>Default inputs represent an illustrative customer, not an actual person.</p>
              <p>Response propensity is not causal uplift or guaranteed conversion.</p>
              <p>Historical model performance may not generalize to current customers.</p>
              <p>Review demographic fairness and feature availability before deployment.</p>
            </div>
          </article>

        </div>
      </div>
    </motion.section>
  );
}
