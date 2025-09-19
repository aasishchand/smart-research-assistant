import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Search, Upload, BarChart3, FileText, Clock, DollarSign } from 'lucide-react';
import QuestionForm from './components/QuestionForm';
import FileUpload from './components/FileUpload';
import Dashboard from './components/Dashboard';
import ReportView from './components/ReportView';

function Navigation() {
  const location = useLocation();
  
  const navItems = [
    { path: '/', label: 'Ask Question', icon: Search },
    { path: '/upload', label: 'Upload Files', icon: Upload },
    { path: '/dashboard', label: 'Dashboard', icon: BarChart3 },
  ];

  return (
    <nav className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <div className="flex-shrink-0 flex items-center">
              <FileText className="h-8 w-8 text-primary-600" />
              <span className="ml-2 text-xl font-bold text-gray-900">Smart Research Assistant</span>
            </div>
          </div>
          
          <div className="flex space-x-8">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium ${
                    isActive
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="h-4 w-4 mr-2" />
                  {item.label}
                </Link>
              );
            })}
          </div>
        </div>
      </div>
    </nav>
  );
}

function UsageCounter() {
  const [usage, setUsage] = useState({ 
    questions: 0, 
    reports: 0, 
    credits: 100,
    creditsUsed: 0,
    creditsRemaining: 100 
  });

  useEffect(() => {
    const fetchUsageStats = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/usage');
        if (response.ok) {
          const data = await response.json();
          setUsage({
            questions: data.totalQuestions || 0,
            reports: data.totalReports || 0,
            credits: data.creditsRemaining || 100,
            creditsUsed: data.creditsUsed || 0,
            creditsRemaining: data.creditsRemaining || 100
          });
        }
      } catch (error) {
        console.error('Error fetching usage stats:', error);
      }
    };

    // Fetch initial data
    fetchUsageStats();

    // Set up interval to refresh every 30 seconds
    const interval = setInterval(fetchUsageStats, 30000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="bg-primary-50 border border-primary-200 rounded-lg p-4 mb-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <div className="flex items-center">
            <Search className="h-5 w-5 text-primary-600 mr-2" />
            <span className="text-sm text-gray-600">Questions: </span>
            <span className="font-semibold text-primary-600">{usage.questions}</span>
          </div>
          <div className="flex items-center">
            <FileText className="h-5 w-5 text-primary-600 mr-2" />
            <span className="text-sm text-gray-600">Reports: </span>
            <span className="font-semibold text-primary-600">{usage.reports}</span>
          </div>
          <div className="flex items-center">
            <DollarSign className="h-5 w-5 text-green-600 mr-2" />
            <span className="text-sm text-gray-600">Credits: </span>
            <span className="font-semibold text-green-600">{usage.credits}</span>
          </div>
        </div>
        <div className="text-xs text-gray-500">
          <Clock className="h-4 w-4 inline mr-1" />
          Updated in real-time
        </div>
      </div>
    </div>
  );
}

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navigation />
        
        <main className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <UsageCounter />
          
          <Routes>
            <Route path="/" element={<QuestionForm />} />
            <Route path="/upload" element={<FileUpload />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/report/:id" element={<ReportView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
