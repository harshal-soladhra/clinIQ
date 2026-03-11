import React, { useState } from 'react';

const ResultReport = ({ result, onReset }) => {
  const [expandedIndex, setExpandedIndex] = useState(null);

  const getConfidenceColor = (percent) => {
    if (percent < 40) return 'bg-yellow-400';
    if (percent < 70) return 'bg-orange-500';
    return 'bg-red-600';
  };

  const getUrgencyColor = (urgency) => {
    switch (urgency?.toUpperCase()) {
      case 'EMERGENCY': return 'text-red-700 bg-red-100 border-red-200';
      case 'URGENT': return 'text-orange-700 bg-orange-100 border-orange-200';
      default: return 'text-blue-700 bg-blue-100 border-blue-200';
    }
  };

  if (result.error) {
    return (
      <div className="max-w-4xl mx-auto my-8 p-8 bg-red-50 border border-red-200 rounded-xl text-center">
        <h2 className="text-2xl font-bold text-red-800 mb-4">⚠️ Clinical Alert</h2>
        <p className="text-red-700 text-lg">{result.error}</p>
        <button onClick={onReset} className="mt-6 bg-red-600 text-white px-6 py-2 rounded-lg font-semibold">New Case</button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto my-8 space-y-8 animate-in fade-in duration-500">
      
      {/* Risk Flags Section */}
      {result.risks && (result.risks.red_flags?.length > 0 || result.risks.immediate_action_required) && (
        <div className={`p-4 rounded-xl border-2 ${result.risks.immediate_action_required ? 'border-red-500 bg-red-50' : 'border-orange-200 bg-orange-50'}`}>
          <h3 className="text-xl font-bold text-red-800 mb-3 flex items-center">
            <span className="mr-2">⚠️</span> Critical Risk Flags
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.risks.red_flags.map((flag, i) => (
              <div key={i} className="flex items-start bg-white p-3 rounded-lg shadow-sm">
                <span className="text-red-500 font-bold mr-2">•</span>
                <p className="text-sm font-medium">{flag}</p>
              </div>
            ))}
            {result.risks.drug_interactions?.map((item, i) => (
              <div key={i} className="flex items-start bg-blue-50 p-3 rounded-lg shadow-sm border border-blue-100">
                <span className="mr-2">💊</span>
                <p className="text-sm font-medium text-blue-800">{item}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Diagnoses Section */}
      <section>
        <h2 className="text-2xl font-bold text-slate-800 mb-4 flex items-center">
          <span className="mr-2">📋</span> Differential Diagnoses
        </h2>
        <div className="grid gap-4">
          {result.diagnoses?.map((diag, i) => (
            <div key={i} className="medical-card">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-xl font-bold text-slate-900">{diag.condition}</h3>
                <span className="text-sm font-bold px-3 py-1 rounded-full bg-slate-100">
                  {diag.confidence_percent}% Confidence
                </span>
              </div>
              
              <div className="w-full bg-slate-100 rounded-full h-2.5 mb-4">
                <div 
                  className={`h-2.5 rounded-full transition-all duration-1000 ${getConfidenceColor(diag.confidence_percent)}`}
                  style={{ width: `${diag.confidence_percent}%` }}
                ></div>
              </div>

              <div className="mt-4">
                <button 
                  onClick={() => setExpandedIndex(expandedIndex === i ? null : i)}
                  className="text-blue-600 text-sm font-semibold flex items-center hover:underline"
                >
                  {expandedIndex === i ? 'Hide Clinical Reasoning' : 'View Clinical Reasoning'}
                  <span className="ml-1 text-[10px]">{expandedIndex === i ? '▲' : '▼'}</span>
                </button>
                {expandedIndex === i && (
                  <div className="mt-3 p-4 bg-slate-50 rounded-lg text-sm text-slate-700 leading-relaxed border-l-4 border-blue-400">
                    <p className="mb-3">{diag.reasoning}</p>
                    <p className="text-xs text-slate-500 font-mono italic">Source: {diag.supporting_evidence}</p>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Recommendations Section */}
      {result.recommendations?.recommended_tests?.length > 0 && (
        <section>
          <h2 className="text-2xl font-bold text-slate-800 mb-4 flex items-center">
            <span className="mr-2">🔬</span> Recommended Next Steps
          </h2>
          <div className="overflow-hidden border border-slate-200 rounded-xl shadow-sm">
            <table className="min-w-full divide-y divide-slate-200 bg-white">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Test/Action</th>
                  <th className="px-6 py-3 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Reasoning</th>
                  <th className="px-6 py-3 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Urgency</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {result.recommendations.recommended_tests.map((test, i) => (
                  <tr key={i}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-bold text-slate-900">{test.test_name}</td>
                    <td className="px-6 py-4 text-sm text-slate-600">{test.reason}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2.5 py-1 rounded-md text-xs font-bold border ${getUrgencyColor(test.urgency)}`}>
                        {test.urgency}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-blue-50 rounded-xl border border-blue-100">
              <h4 className="text-xs font-bold text-blue-600 uppercase mb-1">Specialist Referral</h4>
              <p className="text-lg font-bold text-blue-900">{result.recommendations.specialist_referral || 'None Required'}</p>
            </div>
            <div className="p-4 bg-slate-100 rounded-xl border border-slate-200">
              <h4 className="text-xs font-bold text-slate-600 uppercase mb-1">Follow-up Timeline</h4>
              <p className="text-lg font-bold text-slate-900">{result.recommendations.follow_up_timeline}</p>
            </div>
          </div>
        </section>
      )}

      {/* Summary Box */}
      {result.recommendations?.summary && (
        <section className="bg-gradient-to-r from-blue-700 to-blue-800 p-6 rounded-2xl text-white shadow-lg">
          <h3 className="text-lg font-bold mb-2 flex items-center">
            <span className="mr-2">📝</span> Clinical Summary
          </h3>
          <p className="text-blue-50 leading-relaxed italic">{result.recommendations.summary}</p>
        </section>
      )}

      <div className="flex justify-center pt-8">
        <button 
          onClick={onReset}
          className="bg-slate-800 hover:bg-slate-900 text-white font-bold py-3 px-10 rounded-xl transition duration-200 shadow-md"
        >
          Analyze New Patient
        </button>
      </div>
    </div>
  );
};

export default ResultReport;
