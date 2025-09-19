import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, FileText, Search, Clock, ExternalLink, RefreshCw } from 'lucide-react';

const Dashboard = () => {
  const [stats, setStats] = useState({
    totalQuestions: 0,
    totalReports: 0,
    creditsUsed: 0,
    creditsRemaining: 100,
    documentsUploaded: 0,
    liveSourcesActive: 0
  });

  const [recentReports, setRecentReports] = useState([]);

  const [liveSources, setLiveSources] = useState([
    {
      name: "Hacker News Top Stories",
      status: "active",
      lastUpdate: new Date(Date.now() - 15 * 60 * 1000),
      articlesIngested: 1247,
      type: "news",
      url: "https://hacker-news.firebaseio.com/v0/topstories.json"
    },
    {
      name: "ArXiv Recent Papers",
      status: "active", 
      lastUpdate: new Date(Date.now() - 30 * 60 * 1000),
      articlesIngested: 892,
      type: "research",
      url: "http://export.arxiv.org/api/query"
    },
    {
      name: "Reddit Technology",
      status: "active",
      lastUpdate: new Date(Date.now() - 5 * 60 * 1000),
      articlesIngested: 2156,
      type: "social",
      url: "https://www.reddit.com/r/technology.json"
    },
    {
      name: "GitHub Trending",
      status: "active",
      lastUpdate: new Date(Date.now() - 10 * 60 * 1000),
      articlesIngested: 543,
      type: "code",
      url: "https://api.github.com/search/repositories"
    }
  ]);

  // Fetch usage statistics from backend
  const fetchUsageStats = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/usage');
      if (response.ok) {
        const data = await response.json();
        setStats(prevStats => ({
          ...prevStats,
          totalQuestions: data.totalQuestions || 0,
          totalReports: data.totalReports || 0,
          creditsUsed: data.creditsUsed || 0,
          creditsRemaining: data.creditsRemaining || 100,
          documentsUploaded: data.totalDocuments || 0
        }));
      }
    } catch (error) {
      console.log('Error fetching usage stats');
    }
  };

  // Fetch recent reports from backend
  const fetchRecentReports = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/reports?limit=5');
      if (response.ok) {
        const reports = await response.json();
        setRecentReports(reports.map(report => ({
          id: report.id,
          question: report.question,
          timestamp: new Date(report.timestamp),
          sources: report.sources ? report.sources.length : 0,
          keyTakeaways: report.keyTakeaways || [],
          summary: report.summary || '',
          confidence: report.confidence || 0,
          processingTime: report.processingTime || 0
        })));
      }
    } catch (error) {
      console.log('Error fetching recent reports');
    }
  };

  // Fetch live sources from backend
  const fetchLiveSources = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/live-sources');
      if (response.ok) {
        const sources = await response.json();
        setLiveSources(sources.map(source => ({
          name: source.name,
          status: source.status === 'active' ? 'active' : 'inactive',
          lastUpdate: new Date(source.last_updated || Date.now()),
          articlesIngested: source.recent_content_count || 0,
          type: source.type,
          url: source.url || '#'
        })));
        
        // Update live sources count in stats
        const activeCount = sources.filter(s => s.status === 'active').length;
        setStats(prevStats => ({
          ...prevStats,
          liveSourcesActive: activeCount
        }));
      }
    } catch (error) {
      console.log('Error fetching live sources');
    }
  };

  const refreshSources = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/refresh-sources', {
        method: 'POST'
      });
      if (response.ok) {
        // Refresh the sources list after triggering refresh
        setTimeout(fetchLiveSources, 2000);
      }
    } catch (error) {
      console.log('Error refreshing sources');
    }
  };

  useEffect(() => {
    // Fetch initial data
    fetchUsageStats();
    fetchRecentReports();
    fetchLiveSources();
    
    // Refresh every 30 seconds
    const interval = setInterval(() => {
      fetchUsageStats();
      fetchRecentReports();
      fetchLiveSources();
    }, 30000);
    
    return () => clearInterval(interval);
  }, []);

  const formatTimeAgo = (date) => {
    const now = new Date();
    const diffInMinutes = Math.floor((now - date) / (1000 * 60));
    
    if (diffInMinutes < 60) {
      return `${diffInMinutes} minutes ago`;
    } else if (diffInMinutes < 1440) {
      return `${Math.floor(diffInMinutes / 60)} hours ago`;
    } else {
      return `${Math.floor(diffInMinutes / 1440)} days ago`;
    }
  };

  return (
    <div className="space-y-6">
      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card p-6">
          <div className="flex items-center">
            <Search className="h-8 w-8 text-blue-600 mr-3" />
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.totalQuestions}</p>
              <p className="text-sm text-gray-600">Questions Asked</p>
            </div>
          </div>
        </div>
        
        <div className="card p-6">
          <div className="flex items-center">
            <FileText className="h-8 w-8 text-green-600 mr-3" />
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.totalReports}</p>
              <p className="text-sm text-gray-600">Reports Generated</p>
            </div>
          </div>
        </div>
        
        <div className="card p-6">
          <div className="flex items-center">
            <TrendingUp className="h-8 w-8 text-purple-600 mr-3" />
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.creditsUsed}</p>
              <p className="text-sm text-gray-600">Credits Used</p>
            </div>
          </div>
        </div>
        
        <div className="card p-6">
          <div className="flex items-center">
            <BarChart3 className="h-8 w-8 text-orange-600 mr-3" />
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.documentsUploaded}</p>
              <p className="text-sm text-gray-600">Documents Uploaded</p>
            </div>
          </div>
        </div>
      </div>

      {/* Usage Chart */}
      <div className="card p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Credit Usage</h3>
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">Credits Used</span>
            <span className="text-sm font-medium text-gray-900">{stats.creditsUsed}/{stats.creditsUsed + stats.creditsRemaining}</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-primary-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${(stats.creditsUsed / (stats.creditsUsed + stats.creditsRemaining)) * 100}%` }}
            ></div>
          </div>
          <div className="flex justify-between text-xs text-gray-500">
            <span>Questions: {stats.totalQuestions} credits</span>
            <span>Reports: {stats.totalReports} credits</span>
          </div>
        </div>
      </div>

      {/* Recent Reports */}
      <div className="card p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Recent Reports</h3>
          <button className="text-primary-600 hover:text-primary-700 text-sm font-medium">
            View All
          </button>
        </div>
        
        <div className="space-y-6">
          {recentReports.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <FileText className="h-12 w-12 mx-auto mb-4 text-gray-300" />
              <p>No reports generated yet</p>
              <p className="text-sm">Ask a research question to generate your first report</p>
            </div>
          ) : (
            recentReports.map((report) => (
              <div key={report.id} className="border border-gray-200 rounded-lg p-6 hover:bg-gray-50 transition-colors duration-200">
                <div className="flex justify-between items-start mb-4">
                  <h4 className="font-semibold text-gray-900 flex-1 mr-4 text-lg">
                    {report.question}
                  </h4>
                  <div className="flex items-center text-xs text-gray-500">
                    <Clock className="h-3 w-3 mr-1" />
                    {formatTimeAgo(report.timestamp)}
                  </div>
                </div>
                
                {/* Detailed Analysis Section */}
                {report.summary && (
                  <div className="mb-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-2">📊 Detailed Analysis:</h5>
                    <p className="text-sm text-gray-600 bg-blue-50 p-3 rounded-lg border-l-4 border-blue-400">
                      {report.summary}
                    </p>
                  </div>
                )}
                
                {/* Key Takeaways Section */}
                {report.keyTakeaways && report.keyTakeaways.length > 0 && (
                  <div className="mb-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-2">🔑 Key Takeaways:</h5>
                    <ul className="list-none space-y-2">
                      {report.keyTakeaways.map((takeaway, index) => (
                        <li key={index} className="text-sm text-gray-700 bg-green-50 p-2 rounded-lg border-l-4 border-green-400 flex items-start">
                          <span className="text-green-600 mr-2">•</span>
                          {takeaway}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                
                {/* Report Metrics */}
                <div className="flex justify-between items-center pt-4 border-t border-gray-100">
                  <div className="flex items-center space-x-4 text-xs text-gray-500">
                    <span className="flex items-center">
                      <FileText className="h-3 w-3 mr-1" />
                      {report.sources} sources cited
                    </span>
                    {report.confidence > 0 && (
                      <span className="flex items-center">
                        <TrendingUp className="h-3 w-3 mr-1" />
                        {Math.round(report.confidence * 100)}% confidence
                      </span>
                    )}
                    {report.processingTime > 0 && (
                      <span className="flex items-center">
                        <Clock className="h-3 w-3 mr-1" />
                        {report.processingTime.toFixed(1)}s processing
                      </span>
                    )}
                  </div>
                  <button className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center">
                    View Full Report
                    <ExternalLink className="h-3 w-3 ml-1" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Live Data Sources */}
      <div className="card p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Live Data Sources</h3>
          <div className="flex items-center space-x-3">
            <div className="flex items-center text-sm text-green-600">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
              {liveSources.filter(s => s.status === 'active').length} of {liveSources.length} active
            </div>
            <button 
              onClick={refreshSources}
              className="flex items-center text-sm text-blue-600 hover:text-blue-700 font-medium"
            >
              <RefreshCw className="h-4 w-4 mr-1" />
              Refresh
            </button>
          </div>
        </div>
        
        <div className="space-y-3">
          {liveSources.map((source, index) => (
            <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center space-x-3">
                <div className={`w-3 h-3 rounded-full ${
                  source.status === 'active' ? 'bg-green-500' : 'bg-red-500'
                }`}></div>
                <div>
                  <div className="flex items-center space-x-2">
                    <p className="font-medium text-gray-900">{source.name}</p>
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      source.type === 'news' ? 'bg-blue-100 text-blue-800' :
                      source.type === 'research' ? 'bg-purple-100 text-purple-800' :
                      source.type === 'social' ? 'bg-orange-100 text-orange-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {source.type}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500">
                    {source.articlesIngested.toLocaleString()} recent articles
                  </p>
                </div>
              </div>
              
              <div className="text-right">
                <p className="text-sm text-gray-600">
                  Last update: {formatTimeAgo(source.lastUpdate)}
                </p>
                <p className={`text-xs font-medium ${
                  source.status === 'active' ? 'text-green-600' : 'text-red-600'
                }`}>
                  {source.status === 'active' ? 'Active' : 'Inactive'}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200 text-left">
            <Search className="h-6 w-6 text-primary-600 mb-2" />
            <p className="font-medium text-gray-900">Ask New Question</p>
            <p className="text-sm text-gray-600">Start a new research query</p>
          </button>
          
          <button className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200 text-left">
            <FileText className="h-6 w-6 text-green-600 mb-2" />
            <p className="font-medium text-gray-900">Upload Documents</p>
            <p className="text-sm text-gray-600">Add more research materials</p>
          </button>
          
          <button className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200 text-left">
            <TrendingUp className="h-6 w-6 text-purple-600 mb-2" />
            <p className="font-medium text-gray-900">View Analytics</p>
            <p className="text-sm text-gray-600">Detailed usage statistics</p>
          </button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;