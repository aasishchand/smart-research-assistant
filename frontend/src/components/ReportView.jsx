import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { FileText, Clock, ExternalLink, Download, Share2, Bookmark } from 'lucide-react';

const ReportView = () => {
  const { id } = useParams();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulate loading a specific report
    setTimeout(() => {
      setReport({
        id: id,
        question: "What are the latest trends in artificial intelligence for healthcare?",
        timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000),
        summary: `Artificial Intelligence is revolutionizing healthcare across multiple domains, with significant advancements in diagnostics, treatment personalization, and operational efficiency.

**Diagnostic Improvements**
AI-powered diagnostic tools are showing remarkable accuracy improvements, with some systems achieving 95% accuracy in medical imaging analysis. Machine learning algorithms are particularly effective in radiology, pathology, and dermatology, where pattern recognition is crucial.

**Personalized Treatment**
AI is enabling more personalized treatment approaches by analyzing vast amounts of patient data, including genetic information, medical history, and real-time health metrics. This has led to more effective treatment plans and reduced adverse reactions.

**Operational Efficiency**
Healthcare institutions are leveraging AI for administrative tasks, resource allocation, and predictive maintenance of medical equipment. This has resulted in cost savings of up to 30% in some facilities.

**Challenges and Considerations**
Despite the promising developments, challenges remain in data privacy, regulatory compliance, and ensuring equitable access to AI-powered healthcare solutions.`,
        keyTakeaways: [
          "AI diagnostics improving accuracy by 23% across major medical imaging applications",
          "Telemedicine adoption increased 300% post-pandemic, with AI-powered triage systems",
          "Drug discovery timelines reduced by 40% with AI-assisted molecular analysis",
          "Personalized medicine showing 35% better patient outcomes",
          "Healthcare costs reduced by 15-30% through AI optimization"
        ],
        sources: [
          {
            title: "AI in Medical Imaging: A Comprehensive Review",
            description: "Recent study on AI applications in radiology and pathology",
            url: "https://example.com/ai-medical-imaging",
            type: "Research Paper",
            date: "2024-01-15"
          },
          {
            title: "Healthcare AI Market Report 2024",
            description: "Market analysis and trends in healthcare AI adoption",
            url: "https://example.com/healthcare-ai-market",
            type: "Market Report",
            date: "2024-01-10"
          },
          {
            title: "Telemedicine Growth Post-Pandemic",
            description: "Analysis of telemedicine adoption and AI integration",
            url: "https://example.com/telemedicine-growth",
            type: "News Article",
            date: "2024-01-08"
          },
          {
            title: "AI Drug Discovery Breakthrough",
            description: "Latest developments in AI-powered pharmaceutical research",
            url: "https://example.com/ai-drug-discovery",
            type: "Research Paper",
            date: "2024-01-05"
          },
          {
            title: "Personalized Medicine with AI",
            description: "Case studies on AI-driven personalized treatment approaches",
            url: "https://example.com/personalized-medicine-ai",
            type: "Clinical Study",
            date: "2024-01-03"
          }
        ],
        metadata: {
          processingTime: "2.3 seconds",
          confidence: 0.92,
          freshDataIncluded: true,
          lastUpdated: new Date()
        }
      });
      setLoading(false);
    }, 1000);
  }, [id]);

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

  const getSourceTypeColor = (type) => {
    const colors = {
      'Research Paper': 'bg-blue-100 text-blue-800',
      'Market Report': 'bg-green-100 text-green-800',
      'News Article': 'bg-yellow-100 text-yellow-800',
      'Clinical Study': 'bg-purple-100 text-purple-800',
      'Blog Post': 'bg-gray-100 text-gray-800'
    };
    return colors[type] || 'bg-gray-100 text-gray-800';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Report not found</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Report Header */}
      <div className="card p-6">
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-gray-900 mb-2">
              {report.question}
            </h1>
            <div className="flex items-center space-x-4 text-sm text-gray-500">
              <div className="flex items-center">
                <Clock className="h-4 w-4 mr-1" />
                Generated {formatTimeAgo(report.timestamp)}
              </div>
              <div className="flex items-center">
                <FileText className="h-4 w-4 mr-1" />
                {report.sources.length} sources
              </div>
              <div className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs">
                Fresh Data Included
              </div>
            </div>
          </div>
          
          <div className="flex space-x-2">
            <button className="btn-secondary flex items-center">
              <Bookmark className="h-4 w-4 mr-2" />
              Save
            </button>
            <button className="btn-secondary flex items-center">
              <Share2 className="h-4 w-4 mr-2" />
              Share
            </button>
            <button className="btn-primary flex items-center">
              <Download className="h-4 w-4 mr-2" />
              Export
            </button>
          </div>
        </div>

        {/* Metadata */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 p-4 bg-gray-50 rounded-lg">
          <div>
            <p className="text-xs text-gray-500">Processing Time</p>
            <p className="font-medium text-gray-900">{report.metadata.processingTime}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500">Confidence Score</p>
            <p className="font-medium text-gray-900">{(report.metadata.confidence * 100).toFixed(1)}%</p>
          </div>
          <div>
            <p className="text-xs text-gray-500">Last Updated</p>
            <p className="font-medium text-gray-900">{formatTimeAgo(report.metadata.lastUpdated)}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500">Fresh Data</p>
            <p className="font-medium text-green-600">
              {report.metadata.freshDataIncluded ? 'Included' : 'Not Available'}
            </p>
          </div>
        </div>
      </div>

      {/* Key Takeaways */}
      <div className="card p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Key Takeaways</h2>
        <div className="space-y-3">
          {report.keyTakeaways.map((takeaway, index) => (
            <div key={index} className="flex items-start space-x-3">
              <div className="bg-primary-100 text-primary-600 rounded-full w-6 h-6 flex items-center justify-center text-sm font-bold flex-shrink-0 mt-0.5">
                {index + 1}
              </div>
              <p className="text-gray-700">{takeaway}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Detailed Analysis */}
      <div className="card p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Detailed Analysis</h2>
        <div className="prose max-w-none">
          <div className="text-gray-700 whitespace-pre-wrap leading-relaxed">
            {report.summary}
          </div>
        </div>
      </div>

      {/* Sources & Citations */}
      <div className="card p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Sources & Citations</h2>
        <div className="space-y-4">
          {report.sources.map((source, index) => (
            <div key={index} className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors duration-200">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <span className="bg-primary-100 text-primary-800 px-2 py-1 rounded text-sm font-medium">
                      [{index + 1}]
                    </span>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${getSourceTypeColor(source.type)}`}>
                      {source.type}
                    </span>
                    <span className="text-xs text-gray-500">{source.date}</span>
                  </div>
                  <h3 className="font-medium text-gray-900 mb-1">{source.title}</h3>
                  <p className="text-sm text-gray-600 mb-2">{source.description}</p>
                </div>
                
                <a
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary-600 hover:text-primary-700 flex items-center text-sm font-medium ml-4"
                >
                  View Source
                  <ExternalLink className="h-3 w-3 ml-1" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Related Questions */}
      <div className="card p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Related Questions</h2>
        <div className="space-y-2">
          {[
            "How is AI being regulated in healthcare?",
            "What are the costs of implementing AI in hospitals?",
            "Which companies are leading healthcare AI innovation?",
            "What are the ethical considerations of AI in medicine?"
          ].map((question, index) => (
            <button
              key={index}
              className="w-full text-left p-3 bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors duration-200 text-sm text-gray-700"
            >
              {question}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ReportView;