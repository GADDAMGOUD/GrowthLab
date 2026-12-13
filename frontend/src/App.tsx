import { Routes, Route, Navigate } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import Layout from './components/Layout';
import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import DataExplorer from './pages/DataExplorer';
import ExperimentLab from './pages/ExperimentLab';
import StatisticalIntelligence from './pages/StatisticalIntelligence';
import CustomerIntelligence from './pages/CustomerIntelligence';
import MLStudio from './pages/MLStudio';
import ConversionPredictor from './pages/ConversionPredictor';
import GrowthOptimizer from './pages/GrowthOptimizer';
import Reports from './pages/Reports';

const PageTransition = ({ children }: { children: React.ReactNode }) => (
  <AnimatePresence mode="wait">
    <motion.div
      key={window.location.pathname}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3, ease: [0.25, 0.46, 0.45, 0.94] }}
    >
      {children}
    </motion.div>
  </AnimatePresence>
);

function App() {
  return (
    <Layout>
      <AnimatePresence mode="wait">
        <Routes>
          <Route path="/" element={<Navigate to="/home" replace />} />
          <Route path="/dashboard" element={<PageTransition><Dashboard /></PageTransition>} />
          <Route path="/explorer" element={<PageTransition><DataExplorer /></PageTransition>} />
          <Route path="/experiment" element={<PageTransition><ExperimentLab /></PageTransition>} />
          <Route path="/statistics" element={<PageTransition><StatisticalIntelligence /></PageTransition>} />
          <Route path="/customers" element={<PageTransition><CustomerIntelligence /></PageTransition>} />
          <Route path="/ml" element={<PageTransition><MLStudio /></PageTransition>} />
          <Route path="/predict" element={<PageTransition><ConversionPredictor /></PageTransition>} />
          <Route path="/optimizer" element={<PageTransition><GrowthOptimizer /></PageTransition>} />
          <Route path="/reports" element={<PageTransition><Reports /></PageTransition>} />
          <Route path="/home" element={<PageTransition><Home /></PageTransition>} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </AnimatePresence>
    </Layout>
  );
}

export default App;

