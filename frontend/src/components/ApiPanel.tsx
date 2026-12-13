import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
function Value({value}:{value:unknown}) {
 if(value===null || value===undefined) return <span className="text-slate-400">Not available</span>;
 if(Array.isArray(value)) return <div className="space-y-2">{value.map((v,i)=><div key={i} className="border-l border-slate-700 pl-3"><Value value={v}/></div>)}</div>;
 if(typeof value==='object') return <dl className="space-y-2">{Object.entries(value).map(([k,v])=><div key={k} className="border-b border-slate-800 py-2"><dt className="text-xs text-slate-400 capitalize">{k.replace(/_/g,' ')}</dt><dd className="break-words"><Value value={v}/></dd></div>)}</dl>;
 return <span>{typeof value==='number'?Number.isInteger(value)?value.toLocaleString():Math.abs(value)<0.0001&&value!==0?value.toExponential(4):Number(value.toPrecision(6)).toString():String(value)}</span>;
}
export function ApiPanel({title,path}:{title:string;path:string}) {
 const [data,setData]=useState<unknown>(null); const [error,setError]=useState(''); const [loading,setLoading]=useState(true); const [attempt,setAttempt]=useState(0);
 useEffect(()=>{const controller=new AbortController();setLoading(true);setError('');fetch('/api'+path,{signal:controller.signal}).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json()}).then(v=>{if(!controller.signal.aborted)setData(v)}).catch(e=>{if(!controller.signal.aborted)setError(String(e))}).finally(()=>{if(!controller.signal.aborted)setLoading(false)});return ()=>controller.abort()},[path,attempt]);
 return <motion.article initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} className="rounded-xl border border-slate-700 bg-slate-900 p-5 min-w-0"><h2 className="text-xl font-semibold mb-4">{title}</h2>{loading?<p>Loading live data...</p>:error?<div role="alert"><p className="text-red-300">{error}. Check backend connection.</p><button className="mt-3 bg-slate-700 rounded px-3 py-2" onClick={()=>setAttempt(x=>x+1)}>Retry</button></div>:<Value value={data}/>}</motion.article>;
}
export function AnalyticsPage({title,description,panels}:{title:string;description:string;panels:[string,string][]}) {return <section className="p-6 text-slate-100"><h1 className="text-3xl font-bold mb-2">{title}</h1><p className="text-slate-400 mb-6">{description}</p><div className="grid gap-5 xl:grid-cols-2">{panels.map(([label,path])=><ApiPanel key={path} title={label} path={path}/>)}</div></section>}
