import { HashRouter as Router, Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { Layout } from './components/Layout';
import { Home } from './pages/Home';
import { History } from './pages/History';
import { GeneratedFiles } from './pages/GeneratedFiles';
import { SettingsPage } from './pages/Settings';
import { JobDetail } from './pages/JobDetail';
import './App.css';

function App() {
  return (
    <AppProvider>
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/job/:jobId" element={<JobDetail />} />
            <Route path="/history" element={<History />} />
            <Route path="/generated-files" element={<GeneratedFiles />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </Layout>
      </Router>
    </AppProvider>
  );
}

export default App;
