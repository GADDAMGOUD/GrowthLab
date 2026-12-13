import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Wallet, Users, TrendingUp, Target, Calculator } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell } from 'recharts';

type Result = {
  budget: number;
  cost_per_contact: number;
  profit_per_response: number;
  available_customers: number;
  targeted_customers: number;
  campaign_cost: number;
  unused_budget: number;
  expected_responses: number;
  expected_response_rate: number;
  expected_net_profit: number;
  simulated_roi_percent: number;
  random_expected_responses: number;
  random_expected_net_profit: number;
  expected_response_lift_percent: number;
  disclaimer: string;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const tooltip = { backgroundColor: '#0f172a', border: '1px solid #334155', color: '#f8fafc' };
const money = (n: number) => n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export default function GrowthOptimizer() {
  const [budget, setBudget] = useState(2000);
  const [cost, setCost] = useState(10);
  const [profit, setProfit] = useState(100);
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function simulate(b: number, c: number, p: number) {
    setError('');
    setResult(null);

    if (![b,c,p].every(Number.isFinite) || b < 0 || b > 10000000 || c <= 0 || p <= 0) {
      setError('Enter a valid budget and positive contact cost and profit.');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/optimizer/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          budget: b,
          cost_per_contact: c,
          profit_per_response: p
        })
      });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      setResult(await response.json());
    } catch (e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    simulate(2000, 10, 100);
  }, []);

  const cards = result ? [
    { label: 'Targeted customers', value: result.targeted_customers.toLocaleString(), Icon: Users },
    { label: 'Expected responses', value: result.expected_responses.toFixed(2), Icon: Target },
    { label: 'Expected net profit', value: money(result.expected_net_profit), Icon: Wallet },
    { label: 'Simulated ROI', value: result.campaign_cost > 0 ? result.simulated_roi_percent.toFixed(2) + '%' : 'N/A', Icon: TrendingUp }
  ] : [];

  const allocation = result ? [
    { name: 'Campaign cost', value: result.campaign_cost },
    { name: 'Unused budget', value: result.unused_budget }
  ] : [];

  const comparison = result ? [
    { name: 'Probability-based targeting', profit: result.expected_net_profit, responses: result.expected_responses },
    { name: 'Random targeting', profit: result.random_expected_net_profit, responses: result.random_expected_responses }
  ] : [];

  return (
    <motion.section initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">MARKETING DECISION INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">Growth Optimizer</h1>
        <p className="text-slate-400 mt-2">Simulate campaign budgets using model probabilities or synthetic demo data.</p>
        <span className="inline-block mt-3 rounded-lg bg-amber-900 px-3 py-1 text-xs text-amber-200">
          Hypothetical simulation only
        </span>
      </header>

      <article className={panel}>
        <h2 className="text-xl font-semibold flex items-center gap-3">
          <Calculator className="text-emerald-400"/>
          Campaign Budget Simulator
        </h2>
        <p className="text-slate-400 text-sm mt-2 mb-5">
          Set campaign assumptions in hypothetical monetary units.
        </p>

        <fieldset disabled={loading}>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              {label:'Campaign budget',value:budget,setter:setBudget},
              {label:'Cost per contact',value:cost,setter:setCost},
              {label:'Profit per response before contact cost',value:profit,setter:setProfit}
            ].map(f =>
              <label key={f.label} className="block">
                <span className="text-sm text-slate-300">{f.label}</span>
                <input type="number" min="0" step="any" value={f.value}
                  onChange={e => {
                    f.setter(Number(e.target.value));
                    setResult(null);
                  }}
                  className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3"/>
              </label>
            )}
          </div>

          <p className="text-sm text-slate-400 mt-5 mb-3">Quick budget scenarios</p>
          <div className="flex flex-wrap gap-3">
            {[500,1000,2000,3000,5000].map(b =>
              <button key={b} onClick={() => {
                setBudget(b);
                setResult(null);
              }}
                className={'rounded-lg px-4 py-2 ' + (budget===b ? 'bg-emerald-600' : 'bg-slate-800 hover:bg-slate-700')}>
                {b.toLocaleString()}
              </button>
            )}
          </div>

          <button disabled={loading} onClick={() => simulate(budget,cost,profit)}
            className="mt-6 w-full rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 py-3 font-semibold">
            {loading ? 'Running Simulation...' : 'Run Budget Simulation'}
          </button>
        </fieldset>
        {error && <p role="alert" className="text-red-400 mt-4">{error}</p>}
      </article>

      {result && <>
        <p className="rounded-lg border border-amber-700 bg-amber-950 p-4 text-amber-200">
          Data source: {(result as {data_source?: string}).data_source || "Not specified"}
        </p>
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

        <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
          <article className={panel}>
            <h2 className="text-xl font-semibold">Budget Allocation</h2>
            {result.budget > 0 ?
              <ResponsiveContainer width="100%" height={260}>
                <PieChart>
                  <Pie data={allocation} dataKey="value" nameKey="name"
                    innerRadius={65} outerRadius={100} paddingAngle={4}>
                    <Cell fill="#34d399"/>
                    <Cell fill="#475569"/>
                  </Pie>
                  <Tooltip contentStyle={tooltip}/>
                </PieChart>
              </ResponsiveContainer>
              : <p className="py-10 text-slate-400">No budget allocated.</p>}
            <div className="grid grid-cols-2 gap-4">
              <div className="rounded-xl bg-slate-950 p-4">
                <p className="text-sm text-slate-400">Campaign cost</p>
                <p className="text-xl font-bold text-emerald-400 mt-2">{money(result.campaign_cost)}</p>
              </div>
              <div className="rounded-xl bg-slate-950 p-4">
                <p className="text-sm text-slate-400">Unused budget</p>
                <p className="text-xl font-bold mt-2">{money(result.unused_budget)}</p>
              </div>
            </div>
          </article>

          <article className={panel}>
            <h2 className="text-xl font-semibold mb-5">Expected Net Profit Comparison</h2>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={comparison}>
                <CartesianGrid stroke="#1e293b" vertical={false}/>
                <XAxis dataKey="name" stroke="#94a3b8"/>
                <YAxis stroke="#94a3b8"/>
                <Tooltip contentStyle={tooltip}/>
                <Bar dataKey="profit" name="Expected net profit" radius={[6,6,0,0]}>
                  <Cell fill="#34d399"/>
                  <Cell fill="#38bdf8"/>
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <p className="text-slate-400 text-sm mt-3">Both strategies use the same number of customer contacts.</p>
          </article>
        </div>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Expected Campaign Responses</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={comparison}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis stroke="#94a3b8"/>
              <Tooltip contentStyle={tooltip}/>
              <Bar dataKey="responses" name="Expected responses" radius={[8,8,0,0]}>
                <Cell fill="#34d399"/>
                <Cell fill="#38bdf8"/>
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Campaign Strategy Summary</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {[
              ['Available customer pool',result.available_customers.toLocaleString()],
              ['Selected customers',result.targeted_customers.toLocaleString()],
              ['Expected response rate',result.targeted_customers > 0 ? result.expected_response_rate.toFixed(2)+'%' : 'N/A'],
              ['Random expected responses',result.random_expected_responses.toFixed(2)],
              ['Random expected net profit',money(result.random_expected_net_profit)],
              ['Expected response lift vs random',result.random_expected_responses > 0 ? result.expected_response_lift_percent.toFixed(2)+'%' : 'N/A']
            ].map(([label,value]) =>
              <div key={label} className="rounded-xl bg-slate-950 p-4 border border-slate-800">
                <p className="text-sm text-slate-400">{label}</p>
                <p className="text-2xl font-semibold mt-2">{value}</p>
              </div>
            )}
          </div>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold text-emerald-400 mb-4">Recommended Targeting Strategy</h2>
          <p className="text-slate-300">
            Contact {result.targeted_customers} eligible customers from the evaluated pool of {result.available_customers}.
            Retain {money(result.unused_budget)} of unused budget under these assumptions.
          </p>
          <p className="text-slate-400 mt-3">
            Customers are ranked by predicted response probability. A customer is eligible when expected response profit exceeds contact cost.
          </p>
        </article>
      </>}

      <article className={panel}>
        <h2 className="text-xl font-semibold text-amber-400 mb-3">Simulation Limitations</h2>
        <div className="space-y-3 text-sm text-slate-300">
          <p>{result?.disclaimer || 'Hypothetical simulation. No real campaign outcome is guaranteed.'}</p>
          <p>Contact costs and response profits are user-defined assumptions, not observed financial data.</p>
          <p>The simulation uses validated model probabilities locally or synthetic probabilities in the public demo.</p>
          <p>Expected response lift against random targeting is not causal or incremental treatment uplift.</p>
          <p>Validate targeting strategies through randomized experiments before real-world deployment.</p>
        </div>
      </article>
    </motion.section>
  );
}

