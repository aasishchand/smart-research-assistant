import React, { useState } from 'react';
import { Send, Loader2, Sparkles } from 'lucide-react';
import axios from 'axios';

const QuestionForm = () => {
  const [question, setQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    setIsLoading(true);
    setError('');
    
    try {
      const response = await axios.post('http://localhost:8000/api/ask', {
        question: question.trim()
      });
      
      setReport(response.data);
      setQuestion('');
    } catch (err) {
      setError('Failed to process your question. Please try again.');
      console.error('Error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Question Input Form */}
      <div className="card p-6">
        <div className="flex items-center mb-4">
          <Sparkles className="h-6 w-6 text-primary-600 mr-2" />
          <h2 className="text-xl font-semibold text-gray-900">Ask Your Research Question</h2>
        </div>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="question" className="block text-sm font-medium text-gray-700 mb-2">
              What would you like to research?
            </label>
            <textarea
              id="question"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="e.g., What are the latest trends in artificial intelligence for healthcare?"
              className="input-field resize-none h-24"
              disabled={isLoading}
            />
          </div>
          
          <div className="flex justify-between items-center">
            <p className="text-sm text-gray-500">
              Get comprehensive, cited answers from your uploaded documents and live data sources.
            </p>
            <button
              type="submit"
              disabled={!question.trim() || isLoading}
              className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Researching...
                </>
              ) : (
                <>
                  <Send className="h-4 w-4 mr-2" />
                  Ask Question
                </>
              )}
            </button>
          </div>
        </form>

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}
      </div>

      {/* Report Display */}
      {report && (
        <div className="card p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Research Report</h3>
            <div className="flex items-center text-sm text-gray-500 space-x-4">
              <span>Generated: {new Date(report.timestamp).toLocaleString()}</span>
              <span>Sources: {report.sources?.length || 0}</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs">
                Fresh Data Included
              </span>
            </div>
          </div>

          <div className="prose max-w-none">
            <div className="bg-gray-50 p-4 rounded-lg mb-4">
              <h4 className="font-medium text-gray-900 mb-2">Key Takeaways</h4>
              <ul className="list-disc list-inside space-y-1 text-gray-700">
                {report.keyTakeaways?.map((takeaway, index) => (
                  <li key={index}>{takeaway}</li>
                )) || ['Analysis in progress...']}
              </ul>
            </div>

            <div className="mb-4">
              <h4 className="font-medium text-gray-900 mb-2">Detailed Analysis</h4>
              <div className="text-gray-700 whitespace-pre-wrap">
                {report.summary || 'Generating comprehensive analysis...'}
              </div>
            </div>

            {report.sources && report.sources.length > 0 && (
              <div>
                <h4 className="font-medium text-gray-900 mb-2">Sources & Citations</h4>
                <div className="space-y-2">
                  {report.sources.map((source, index) => (
                    <div key={index} className="flex items-start space-x-2 text-sm">
                      <span className="bg-primary-100 text-primary-800 px-2 py-1 rounded text-xs font-medium">
                        [{index + 1}]
                      </span>
                      <div>
                        <p className="font-medium text-gray-900">{source.title}</p>
                        <p className="text-gray-600">{source.description}</p>
                        {source.url && (
                          <a 
                            href={source.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-primary-600 hover:text-primary-700 underline"
                          >
                            View Source
                          </a>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Example Questions */}
      <div className="card p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Example Questions</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {[
            "What are the latest developments in renewable energy technology?",
            "How is AI being used in modern healthcare applications?",
            "What are the current market trends for electric vehicles?",
            "What are the best practices for remote team management?"
          ].map((example, index) => (
            <button
              key={index}
              onClick={() => setQuestion(example)}
              className="text-left p-3 bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors duration-200 text-sm text-gray-700"
              disabled={isLoading}
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default QuestionForm;