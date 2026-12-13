import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import {
  ArrowRight, BarChart3, Database, FlaskConical,
  Activity, Users, Brain, Target, TrendingUp,
  FileText, Layers, Code2, ShieldCheck, Zap
} from 'lucide-react';

const modules = [
  {title:'Executive Dashboard',path:'/dashboard',Icon:BarChart3,description:'Monitor business KPIs, conversion performance and analytical findings.'},
  {title:'Data Explorer',path:'/explorer',Icon:Database,description:'Explore two datasets, preprocessing, feature schemas and 15 EDA visualizations.'},
  {title:'Experiment Lab',path:'/experiment',Icon:FlaskConical,description:'Analyze A/B experiments and calculate prospective sample sizes.'},
  {title:'Statistical Intelligence',path:'/statistics',Icon:Activity,description:'Evaluate hypothesis tests, confidence intervals, effect sizes and experiment integrity.'},
  {title:'Customer Intelligence',path:'/customers',Icon:Users,description:'Discover customer segments using RFM features and K-Means clustering.'},
  {title:'ML Studio',path:'/ml',Icon:Brain,description:'Compare machine learning models, calibration, evaluation metrics and SHAP explanations.'},
  {title:'Conversion Predictor',path:'/predict',Icon:Target,description:'Estimate customer campaign response using calibrated probabilities.'},
  {title:'Growth Optimizer',path:'/optimizer',Icon:TrendingUp,description:'Simulate budget allocation and probability-based customer targeting.'},
  {title:'Reports',path:'/reports',Icon:FileText,description:'Explore business reports and export analytical findings.'}
];

const workflow = [
  ['01','Data Collection','Two public marketing datasets'],
  ['02','Data Preparation','Cleaning and feature engineering'],
  ['03','Exploratory Analysis','Visualizations and business insights'],
  ['04','Experimentation','Statistical testing and power analysis'],
  ['05','Machine Learning','Model selection, calibration and SHAP'],
  ['06','Decision Support','Prediction, simulation and reporting']
];

const technologies = [
  'Python','Pandas','NumPy','Scikit-learn',
  'XGBoost','SciPy','Statsmodels','SHAP',
  'FastAPI','React','TypeScript','Tailwind CSS',
  'Framer Motion','Recharts','Vite','Pytest'
];

const panel = 'rounded-2xl border border-slate-700 bg-slate-900 p-6';

export default function Home() {
  return (
    <motion.section initial={{opacity:0}} animate={{opacity:1}}
      className="p-6 space-y-10 text-slate-100">

      <div className="relative overflow-hidden rounded-3xl border border-slate-700 bg-slate-900 p-8 md:p-14">

        <motion.div
          animate={{scale:[1,1.15,1],opacity:[0.15,0.3,0.15]}}
          transition={{duration:8,repeat:Infinity}}
          className="absolute -top-24 -right-24 h-96 w-96 rounded-full bg-emerald-500 blur-3xl pointer-events-none"/>

        <div className="absolute -bottom-24 -left-24 h-80 w-80 rounded-full bg-blue-600 opacity-10 blur-3xl pointer-events-none"/>

        <div className="relative grid grid-cols-1 xl:grid-cols-2 gap-10 items-center">

          <motion.div initial={{opacity:0,x:-20}}
            animate={{opacity:1,x:0}} transition={{duration:0.6}}>

            <div className="inline-flex items-center gap-2 rounded-full border border-emerald-800 bg-slate-950 px-4 py-2 text-xs text-emerald-400">
              <Zap size={14}/> END-TO-END DATA SCIENCE PLATFORM
            </div>

            <h1 className="text-5xl md:text-7xl font-bold mt-7 tracking-tight">
              Growth<span className="text-emerald-400">Lab</span>
            </h1>

            <h2 className="text-2xl md:text-4xl font-semibold mt-5">
              Turn Experiments into Growth.
            </h2>

            <p className="text-slate-400 text-lg leading-relaxed mt-6 max-w-xl">
              A marketing intelligence platform combining A/B testing,
              statistical analysis, customer segmentation, explainable
              machine learning and campaign optimization.
            </p>

            <div className="flex flex-wrap gap-4 mt-8">
              <Link to="/dashboard"
                className="inline-flex items-center gap-3 rounded-xl bg-emerald-600 hover:bg-emerald-500 px-6 py-4 font-semibold">
                Explore Dashboard <ArrowRight size={20}/>
              </Link>

              <Link to="/experiment"
                className="inline-flex items-center gap-3 rounded-xl border border-slate-600 bg-slate-950 hover:bg-slate-800 px-6 py-4 font-semibold">
                <FlaskConical size={20}/> Experiment Lab
              </Link>
            </div>
          </motion.div>

          <motion.div initial={{opacity:0,y:20}}
            animate={{opacity:1,y:0}} transition={{duration:0.7}}
            className="rounded-2xl border border-slate-700 bg-slate-950 p-6">

            <div className="flex items-center justify-between mb-6">
              <p className="font-semibold">Analytics Pipeline</p>
              <span className="text-xs text-emerald-400">GrowthLab</span>
            </div>

            {[
              {label:'Data Engineering',Icon:Database},
              {label:'Statistical Intelligence',Icon:Activity},
              {label:'Predictive Modeling',Icon:Brain},
              {label:'Business Optimization',Icon:TrendingUp}
            ].map(({label,Icon},i)=>
              <motion.div key={label}
                initial={{opacity:0,x:20}}
                animate={{opacity:1,x:0}}
                transition={{delay:0.3+i*0.15}}
                className="flex items-center gap-4 rounded-xl border border-slate-800 bg-slate-900 p-4 mb-3">
                <div className="rounded-lg bg-slate-800 p-3">
                  <Icon className="text-emerald-400"/>
                </div>
                <div className="flex-1">
                  <p className="font-medium">{label}</p>
                  <p className="text-xs text-slate-400 mt-1">Stage {i+1}</p>
                </div>
                <ArrowRight size={18} className="text-slate-500"/>
              </motion.div>
            )}
          </motion.div>

        </div>
      </div>

      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        {[
          {value:'2',label:'Public datasets',Icon:Database},
          {value:'10',label:'Application pages',Icon:Layers},
          {value:'5',label:'Compared ML models',Icon:Brain},
          {value:'17',label:'REST API routes',Icon:Code2}
        ].map(({value,label,Icon},i)=>
          <motion.article key={label} className={panel}
            initial={{opacity:0,y:15}} animate={{opacity:1,y:0}}
            transition={{delay:i*0.1}} whileHover={{y:-5}}>
            <Icon className="text-emerald-400 mb-4"/>
            <p className="text-4xl font-bold">{value}</p>
            <p className="text-sm text-slate-400 mt-2">{label}</p>
          </motion.article>
        )}
      </div>

      <section>
        <p className="text-emerald-400 text-xs tracking-widest font-semibold">EXPLORE THE PLATFORM</p>
        <h2 className="text-3xl font-bold mt-2 mb-6">Analytics Modules</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {modules.map(({title,path,Icon,description},i)=>
            <motion.div key={path}
              initial={{opacity:0,y:15}}
              whileInView={{opacity:1,y:0}}
              viewport={{once:true}}
              transition={{delay:(i%3)*0.1}}
              whileHover={{y:-5}}>

              <Link to={path}
                className={panel+' block h-full hover:border-emerald-600 transition-colors'}>
                <div className="flex justify-between items-center mb-5">
                  <div className="rounded-xl bg-slate-800 p-3">
                    <Icon className="text-emerald-400"/>
                  </div>
                  <ArrowRight size={20} className="text-slate-400"/>
                </div>
                <h3 className="text-xl font-semibold">{title}</h3>
                <p className="text-sm text-slate-400 leading-relaxed mt-3">
                  {description}
                </p>
              </Link>

            </motion.div>
          )}
        </div>
      </section>

      <section className={panel}>
        <h2 className="text-2xl font-bold mb-6">End-to-End Data Science Workflow</h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
          {workflow.map(([number,title,description])=>
            <div key={number}
              className="rounded-xl border border-slate-800 bg-slate-950 p-5">
              <p className="text-3xl font-bold text-emerald-400">{number}</p>
              <h3 className="font-semibold mt-4">{title}</h3>
              <p className="text-sm text-slate-400 mt-2">{description}</p>
            </div>
          )}
        </div>
      </section>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5">Technology Stack</h2>
          <div className="flex flex-wrap gap-3">
            {technologies.map(t=>
              <span key={t}
                className="rounded-lg border border-slate-700 bg-slate-950 px-4 py-2 text-sm text-slate-300">
                {t}
              </span>
            )}
          </div>
        </article>

        <article className={panel}>
          <h2 className="text-xl font-semibold mb-5 flex items-center gap-3">
            <ShieldCheck className="text-emerald-400"/> Responsible Data Science
          </h2>
          <div className="space-y-4 text-sm text-slate-300">
            <p>Cross-validation based model selection and probability calibration.</p>
            <p>Transparent statistical assumptions and experiment limitations.</p>
            <p>SHAP explanations for the uncalibrated base model.</p>
            <p>Hypothetical campaign economics with explicit assumptions.</p>
            <p>Response prediction is distinguished from causal uplift.</p>
          </div>
        </article>

      </div>

      <section className="rounded-2xl border border-emerald-900 bg-slate-900 p-8 text-center">
        <h2 className="text-2xl font-bold">From Data to Business Decisions</h2>
        <p className="text-slate-400 mt-3">
          Explore the complete analytical journey and its methodological limitations.
        </p>
        <Link to="/reports"
          className="inline-flex items-center gap-3 mt-6 rounded-xl bg-emerald-600 hover:bg-emerald-500 px-6 py-3 font-semibold">
          View Business Reports <ArrowRight size={18}/>
        </Link>
      </section>

      <footer className="border-t border-slate-800 pt-6 pb-4 text-center">
        <p className="font-semibold text-emerald-400">GrowthLab</p>
        <p className="text-sm text-slate-400 mt-2">
          Designed and developed by Gaddam Harsha Goud
        </p>
        <p className="text-xs text-slate-500 mt-2">
          Data Science and Machine Learning Portfolio Project
        </p>
      </footer>

    </motion.section>
  );
}
