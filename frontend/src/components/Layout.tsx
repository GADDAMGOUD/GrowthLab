import { NavLink } from 'react-router-dom';
import type { ReactNode } from 'react';
const links = [['Home','home'],['Executive Dashboard','dashboard'],['Data Explorer','explorer'],['Experiment Lab','experiment'],['Statistical Intelligence','statistics'],['Customer Intelligence','customers'],['ML Studio','ml'],['Conversion Predictor','predict'],['Growth Optimizer','optimizer'],['Reports','reports']];
export default function Layout({children}:{children:ReactNode}) {
 return <div className="min-h-screen bg-slate-950 text-slate-100 md:flex"><aside className="md:w-64 md:shrink-0 p-5 border-r border-slate-800"><h1 className="text-2xl font-bold text-emerald-400 mb-1">GrowthLab</h1><p className="text-xs text-slate-400 mb-6">Turn Experiments into Growth</p><nav className="flex flex-wrap md:flex-col gap-2">{links.map(([label,path])=><NavLink key={path} to={'/'+path} className={({isActive})=>'rounded-lg px-3 py-2 text-sm '+(isActive?'bg-emerald-900 text-emerald-200':'text-slate-300 hover:bg-slate-800')}>{label}</NavLink>)}</nav></aside><main className="flex-1 min-w-0">{children}</main></div>;
}
