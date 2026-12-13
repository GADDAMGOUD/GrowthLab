import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Database, Users, Target, Columns, Search, ExternalLink } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell } from 'recharts';

type AB = {
  rows: number;
  columns: string[];
  unique_users: number;
  conversion_rate_percent: number;
  group_counts: { ad: number; psa: number };
  conversions: { ad: number; psa: number };
};

type Customer = {
  rows: number;
  columns: string[];
  unique_customers: number;
  response_rate_percent: number;
  response_counts: { accepted: number; declined: number };
  income_missing: number;
  filtered_birth_years: number;
};

type Data = {
  marketing_ab: AB;
  marketing_campaign: Customer;
};

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6 min-w-0';
const tooltip = {backgroundColor:'#0f172a',border:'1px solid #334155',color:'#f8fafc'};

const abCharts = [
  ['ab_conversion_rate.png','Conversion Rate by Group'],
  ['ab_conversion_day.png','Conversion by Day']
];

const customerCharts = [
  ['cust_age_dist.png','Customer Age Distribution'],
  ['cust_income_dist.png','Income Distribution'],
  ['cust_recency_dist.png','Purchase Recency'],
  ['cust_web_visits_dist.png','Website Visits'],
  ['cust_spending_by_category.png','Spending by Product Category'],
  ['cust_spending_by_response.png','Spending by Campaign Response'],
  ['cust_response_education.png','Response by Education'],
  ['cust_response_marital.png','Response by Marital Status'],
  ['cust_num_catalog_purchases_by_response.png','Catalog Purchases by Response'],
  ['cust_num_deals_purchases_by_response.png','Deal Purchases by Response'],
  ['cust_num_store_purchases_by_response.png','Store Purchases by Response'],
  ['cust_num_web_purchases_by_response.png','Web Purchases by Response'],
  ['cust_correlation_heatmap.png','Feature Correlation Heatmap']
];

export default function DataExplorer() {
  const [data,setData] = useState<Data|null>(null);
  const [dataset,setDataset] = useState<'ab'|'customer'>('ab');
  const [search,setSearch] = useState('');
  const [error,setError] = useState('');
  const [attempt,setAttempt] = useState(0);
  const [selectedChart,setSelectedChart] = useState<string[]|null>(null);

  useEffect(()=>{
    const controller = new AbortController();
    setError('');
    fetch('/api/datasets/summary',{signal:controller.signal})
      .then(r=>{
        if(!r.ok) throw new Error('HTTP '+r.status);
        return r.json();
      })
      .then(setData)
      .catch(e=>{
        if(!controller.signal.aborted) setError(String(e));
      });
    return ()=>controller.abort();
  },[attempt]);

  if(error) return <div className="p-6 text-red-400">
    {error}
    <button onClick={()=>setAttempt(x=>x+1)}
      className="ml-4 rounded-lg bg-slate-800 px-4 py-2 text-white">Retry</button>
  </div>;

  if(!data) return <div className="p-6 text-slate-300">Loading datasets...</div>;

  const ab = data.marketing_ab;
  const customer = data.marketing_campaign;
  const isAB = dataset==='ab';

  const columns = isAB
    ? ab.columns.filter(c=>c!=='Unnamed: 0')
    : customer.columns;

  const filteredColumns = columns.filter(c=>
    c.toLowerCase().includes(search.toLowerCase())
  );

  const charts = isAB ? abCharts : customerCharts;

  const cards = [
    {label:isAB?'Dataset records':'Cleaned customer records',
      value:(isAB?ab.rows:customer.rows).toLocaleString(),Icon:Database},
    {label:isAB?'Unique users':'Unique customers',
      value:(isAB?ab.unique_users:customer.unique_customers).toLocaleString(),Icon:Users},
    {label:'Cleaned columns',value:columns.length.toString(),Icon:Columns},
    {label:isAB?'Overall conversion rate':'Campaign response rate',
      value:(isAB?ab.conversion_rate_percent:customer.response_rate_percent).toFixed(2)+'%',Icon:Target}
  ];

  const distribution = isAB ? [
    {name:'Advertisement',value:ab.group_counts.ad},
    {name:'PSA control',value:ab.group_counts.psa}
  ] : [
    {name:'Accepted',value:customer.response_counts.accepted},
    {name:'Declined',value:customer.response_counts.declined}
  ];

  const outcomes = isAB ? [
    {name:'Advertisement',value:100*ab.conversions.ad/ab.group_counts.ad},
    {name:'PSA control',value:100*ab.conversions.psa/ab.group_counts.psa}
  ] : [
    {name:'Accepted',value:100*customer.response_counts.accepted/customer.rows},
    {name:'Declined',value:100*customer.response_counts.declined/customer.rows}
  ];

  return (
    <motion.section initial={{opacity:0,y:12}} animate={{opacity:1,y:0}}
      className="p-6 space-y-6 text-slate-100">

      <header>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">DATA INTELLIGENCE</p>
        <h1 className="text-3xl font-bold mt-2">Data Explorer</h1>
        <p className="text-slate-400 mt-2">
          Explore dataset structure, data quality and exploratory analysis.
        </p>
      </header>

      <div className="flex flex-wrap gap-3">
        {([
          ['ab','Marketing A/B Testing'],
          ['customer','Customer Campaign Analytics']
        ] as const).map(([key,label])=>
          <button key={key} onClick={()=>{
            setDataset(key);
            setSearch('');
            setSelectedChart(null);
          }} className={'rounded-xl px-5 py-3 font-semibold '+(dataset===key?'bg-emerald-600':'bg-slate-800 hover:bg-slate-700')}>
            {label}
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {cards.map(({label,value,Icon},i)=>
          <motion.article key={dataset+label} className={panel}
            initial={{opacity:0,y:15}} animate={{opacity:1,y:0}}
            transition={{delay:i*0.08}} whileHover={{y:-4}}>
            <Icon className="text-emerald-400 mb-4"/>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="text-3xl font-bold mt-2">{value}</p>
          </motion.article>
        )}
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-3">Dataset Overview</h2>
        <p className="text-slate-300">
          {isAB
            ? 'Marketing experiment data containing advertisement and public service announcement groups, conversion outcomes and advertisement exposure information.'
            : 'Customer personality and marketing campaign data containing demographic information, purchase behavior, historical campaign acceptance and response outcomes.'}
        </p>
        <a href={isAB
          ?'https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing'
          :'https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis'}
          target="_blank" rel="noreferrer"
          className="inline-flex items-center gap-2 text-emerald-400 mt-4 hover:underline">
          Original Kaggle Dataset <ExternalLink size={16}/>
        </a>
      </article>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <article className={panel}>
          <h2 className="text-xl font-semibold mb-4">
            {isAB?'Experiment Group Distribution':'Campaign Response Distribution'}
          </h2>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={distribution} dataKey="value" nameKey="name"
                innerRadius={65} outerRadius={105} paddingAngle={3}>
                <Cell fill="#34d399"/>
                <Cell fill="#38bdf8"/>
              </Pie>
              <Tooltip contentStyle={tooltip}/>
            </PieChart>
          </ResponsiveContainer>
          <div className="grid grid-cols-2 gap-4">
            {distribution.map((x,i)=>
              <div key={x.name} className="rounded-xl bg-slate-950 p-4">
                <p className={i===0?'text-emerald-400':'text-sky-400'}>{x.name}</p>
                <p className="text-2xl font-bold mt-2">{x.value.toLocaleString()}</p>
              </div>
            )}
          </div>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">
            {isAB?'Conversion Rate by Group':'Response Class Balance'}
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={outcomes}>
              <CartesianGrid stroke="#1e293b" vertical={false}/>
              <XAxis dataKey="name" stroke="#94a3b8"/>
              <YAxis stroke="#94a3b8" unit="%"/>
              <Tooltip contentStyle={tooltip}/>
              <Bar dataKey="value" name="Percentage" radius={[8,8,0,0]}>
                <Cell fill="#34d399"/>
                <Cell fill="#38bdf8"/>
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <p className="text-sm text-slate-400 mt-4">
            {isAB?'Observed conversion rates use each group as its denominator.':'The response target is imbalanced. Model evaluation should not rely on accuracy alone.'}
          </p>
        </article>
      </div>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-5">Data Quality and Preprocessing</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
          {(isAB ? [
            ['Original columns',ab.columns.length.toString()],
            ['Cleaned columns',columns.length.toString()],
            ['Duplicate user IDs',(ab.rows-ab.unique_users).toLocaleString()],
            ['Index column','Removed'],
            ['Record retention','100%'],
            ['Target variable','converted']
          ] : [
            ['Original records',(customer.rows+customer.filtered_birth_years).toLocaleString()],
            ['Cleaned records',customer.rows.toLocaleString()],
            ['Filtered birth years',customer.filtered_birth_years.toString()],
            ['Missing income values',customer.income_missing.toString()],
            ['Duplicate customer IDs',(customer.rows-customer.unique_customers).toLocaleString()],
            ['Target variable','response']
          ]).map(([label,value])=>
            <div key={label} className="rounded-xl bg-slate-950 border border-slate-800 p-4">
              <p className="text-sm text-slate-400">{label}</p>
              <p className="text-xl font-semibold mt-2">{value}</p>
            </div>
          )}
        </div>
        <p className="text-sm text-slate-400 mt-5">
          {isAB
            ? 'The API reports the original index column. It is excluded from the cleaned analytical schema.'
            : 'Anomalous birth years were filtered. Missing income values were retained for preprocessing, with imputation fitted inside the ML pipeline.'}
        </p>
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-4">Searchable Dataset Schema</h2>
        <div className="flex items-center gap-3 rounded-lg border border-slate-700 bg-slate-950 px-4 py-3">
          <Search size={18} className="text-slate-400"/>
          <input value={search} onChange={e=>setSearch(e.target.value)}
            placeholder="Search column names..."
            className="bg-transparent outline-none w-full text-slate-100"/>
        </div>
        <p className="text-sm text-slate-400 my-4">
          Showing {filteredColumns.length} of {columns.length} cleaned columns
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-3">
          {filteredColumns.map(c=>
            <div key={c} className="rounded-lg bg-slate-950 border border-slate-800 p-3 font-mono text-sm break-all">
              {c}
            </div>
          )}
        </div>
        {filteredColumns.length===0 &&
          <p className="text-slate-400 py-4">No matching columns.</p>}
      </article>

      <article className={panel}>
        <h2 className="text-xl font-semibold mb-2">Exploratory Data Analysis Gallery</h2>
        <p className="text-sm text-slate-400 mb-5">
          {charts.length} saved EDA visualizations. Select a chart to enlarge it.
        </p>
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
          {charts.map(chart=>
            <motion.button key={chart[0]} whileHover={{y:-4}}
              onClick={()=>setSelectedChart(chart)}
              className="rounded-xl border border-slate-700 bg-slate-950 p-4 text-left">
              <h3 className="font-semibold mb-3">{chart[1]}</h3>
              <img src={'/eda/'+chart[0]} alt={chart[1]}
                loading="lazy" className="w-full rounded-lg bg-white"/>
            </motion.button>
          )}
        </div>
      </article>

      {selectedChart &&
        <div role="dialog" aria-modal="true" aria-label={selectedChart[1]}
          className="fixed inset-0 z-50 bg-black/90 flex items-center justify-center p-6"
          onClick={()=>setSelectedChart(null)}>
          <div className="w-full max-w-6xl max-h-full overflow-auto rounded-2xl bg-slate-900 p-5"
            onClick={e=>e.stopPropagation()}>
            <div className="flex justify-between items-center gap-4 mb-4">
              <h2 className="text-xl font-semibold">{selectedChart[1]}</h2>
              <button autoFocus onClick={()=>setSelectedChart(null)}
                className="rounded-lg bg-slate-700 px-4 py-2">Close</button>
            </div>
            <img src={'/eda/'+selectedChart[0]} alt={selectedChart[1]}
              className="w-full rounded-xl bg-white"/>
          </div>
        </div>
      }

      <article className={panel}>
        <h2 className="text-xl font-semibold text-emerald-400 mb-4">Business Insights</h2>
        <div className="space-y-3 text-sm text-slate-300">
          {isAB ? <>
            <p>The advertisement group has a higher observed conversion rate than the PSA control group.</p>
            <p>The experiment has unequal observed group sizes. Intended allocation must be verified before causal conclusions.</p>
            <p>Advertisement exposure is a post-treatment variable.</p>
          </> : <>
            <p>Campaign acceptance is a minority outcome, requiring imbalance-aware model evaluation.</p>
            <p>Purchase behavior, spending and customer history support segmentation and response modeling.</p>
            <p>EDA relationships are descriptive and do not establish causality.</p>
          </>}
          <p className="text-amber-300">These datasets are independent and are not joined at customer level.</p>
          <p className="text-slate-400">Dataset summaries are retrieved from the API. Gallery images are saved EDA artifacts.</p>
        </div>
      </article>

    </motion.section>
  );
}
