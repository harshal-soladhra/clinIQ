import React, { useState } from 'react';
import InputForm from './components/InputForm';
import ResultReport from './components/ResultReport';
import ChatWidget from './components/ChatWidget';

function App() {
  const [view, setView] = useState('form');
  const [result, setResult] = useState(null);

  const handleResult = (data) => {
    setResult(data);
    setView('result');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleReset = () => {
    setView('form');
    setResult(null);
  };

  return (
    <div className="min-h-screen pb-20">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 py-4 mb-4 sticky top-0 z-10 shadow-sm">
        <div className="max-w-6xl mx-auto px-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="bg-blue-600 p-1.5 rounded-lg shadow-sm">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 4v16m8-8H4" />
              </svg>
            </div>
            <h1 className="text-2xl font-black text-slate-800 tracking-tight">
              Clin<span className="text-blue-600">IQ</span>
            </h1>
          </div>
          <div className="text-xs font-bold text-slate-400 bg-slate-100 px-3 py-1.5 rounded-full uppercase tracking-widest">
            Clinical Decision Support
          </div>
        </div>
      </header>

      {/* Content */}
      <main className="px-4">
        {view === 'form' ? (
          <InputForm onResult={handleResult} />
        ) : (
          <ResultReport result={result} onReset={handleReset} />
        )}
      </main>

      {/* Footer */}
      <footer className="mt-20 border-t border-slate-200 py-8 text-center text-slate-400 text-sm">
        &copy; 2026 ClinIQ Medical Systems • Evidence-Based Reasoning Engine
      </footer>

      <ChatWidget />
    </div>
  );
}

export default App;
