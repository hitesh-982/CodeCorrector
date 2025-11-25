import { useState } from 'react';
import Editor from '@monaco-editor/react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [buggyCode, setBuggyCode] = useState(
    '# Enter your buggy Python code here\ndef calculate_average(numbers):\n    total = 0\n    for num in numbers:\n        total += num\n    return total / len(numbers)\n\n# Bug: Division by zero when list is empty\nresult = calculate_average([])\nprint(result)'
  );
  const [fixedCode, setFixedCode] = useState('');
  const [explanation, setExplanation] = useState('');
  const [unifiedDiff, setUnifiedDiff] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('fixed'); // 'fixed', 'explanation', 'diff'

  const handleFixCode = async () => {
    if (!buggyCode.trim()) {
      setError('Please enter some code to fix');
      return;
    }

    setLoading(true);
    setError('');
    setFixedCode('');
    setExplanation('');
    setUnifiedDiff('');

    try {
      const response = await axios.post(`${API_URL}/fix`, {
        code: buggyCode
      });

      setFixedCode(response.data.fixed_code);
      setExplanation(response.data.explanation);
      setUnifiedDiff(response.data.unified_diff);
      setActiveTab('fixed');
    } catch (err) {
      console.error('Error fixing code:', err);
      if (err.response) {
        setError(`Error: ${err.response.data.detail || 'Failed to fix code'}`);
      } else if (err.request) {
        setError('Cannot connect to backend. Make sure the server is running on port 8000.');
      } else {
        setError('An unexpected error occurred');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleClearAll = () => {
    setBuggyCode('# Enter your buggy Python code here\n');
    setFixedCode('');
    setExplanation('');
    setUnifiedDiff('');
    setError('');
  };

  const handleLoadExample = () => {
    const example = `def find_max(numbers):
    max_num = numbers[0]
    for i in range(len(numbers)):
        if numbers[i] > max_num:
            max_num = numbers[i]
    return max_num

# Bug: IndexError when list is empty
result = find_max([])
print(result)`;
    setBuggyCode(example);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header glass">
        <div className="header-content">
          <div className="logo">
            <div className="logo-icon">🔧</div>
            <h1 className="gradient-text">Code Corrector</h1>
          </div>
          <p className="subtitle">AI-powered Python code fixing</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {/* Controls */}
        <div className="controls">
          <button
            className="btn btn-primary"
            onClick={handleFixCode}
            disabled={loading}
          >
            {loading ? (
              <>
                <div className="spinner"></div>
                <span>Fixing Code...</span>
              </>
            ) : (
              <>
                <span>✨</span>
                <span>Fix Code</span>
              </>
            )}
          </button>

          <button
            className="btn btn-secondary"
            onClick={handleLoadExample}
            disabled={loading}
          >
            <span>📝</span>
            <span>Load Example</span>
          </button>

          <button
            className="btn btn-outline"
            onClick={handleClearAll}
            disabled={loading}
          >
            <span>🗑️</span>
            <span>Clear All</span>
          </button>
        </div>

        {/* Error Message */}
        {error && (
          <div className="error-message fade-in">
            <span className="error-icon">⚠️</span>
            <span>{error}</span>
          </div>
        )}

        {/* Editor Panels */}
        <div className="editor-container">
          {/* Left Panel - Buggy Code */}
          <div className="editor-panel">
            <div className="panel-header">
              <h2>Buggy Code</h2>
              <span className="panel-badge">Input</span>
            </div>
            <div className="editor-wrapper">
              <Editor
                height="100%"
                defaultLanguage="python"
                theme="vs-dark"
                value={buggyCode}
                onChange={(value) => setBuggyCode(value || '')}
                options={{
                  minimap: { enabled: true },
                  fontSize: 14,
                  lineNumbers: 'on',
                  roundedSelection: true,
                  scrollBeyondLastLine: false,
                  automaticLayout: true,
                  tabSize: 4,
                  wordWrap: 'on',
                }}
              />
            </div>
          </div>

          {/* Right Panel - Fixed Code / Explanation / Diff */}
          <div className="editor-panel">
            <div className="panel-header">
              <h2>Output</h2>
              <div className="tabs">
                <button
                  className={`tab ${activeTab === 'fixed' ? 'active' : ''}`}
                  onClick={() => setActiveTab('fixed')}
                  disabled={!fixedCode}
                >
                  Fixed Code
                </button>
                <button
                  className={`tab ${activeTab === 'explanation' ? 'active' : ''}`}
                  onClick={() => setActiveTab('explanation')}
                  disabled={!explanation}
                >
                  Explanation
                </button>
                <button
                  className={`tab ${activeTab === 'diff' ? 'active' : ''}`}
                  onClick={() => setActiveTab('diff')}
                  disabled={!unifiedDiff}
                >
                  Diff
                </button>
              </div>
            </div>
            <div className="editor-wrapper">
              {activeTab === 'fixed' && (
                <Editor
                  height="100%"
                  defaultLanguage="python"
                  theme="vs-dark"
                  value={fixedCode || '// Fixed code will appear here...'}
                  options={{
                    readOnly: true,
                    minimap: { enabled: true },
                    fontSize: 14,
                    lineNumbers: 'on',
                    roundedSelection: true,
                    scrollBeyondLastLine: false,
                    automaticLayout: true,
                    tabSize: 4,
                    wordWrap: 'on',
                  }}
                />
              )}
              {activeTab === 'explanation' && (
                <div className="explanation-panel">
                  {explanation ? (
                    <div className="explanation-content">
                      <h3>What was fixed:</h3>
                      <p>{explanation}</p>
                    </div>
                  ) : (
                    <p className="placeholder">Explanation will appear here...</p>
                  )}
                </div>
              )}
              {activeTab === 'diff' && (
                <Editor
                  height="100%"
                  defaultLanguage="diff"
                  theme="vs-dark"
                  value={unifiedDiff || '// Unified diff will appear here...'}
                  options={{
                    readOnly: true,
                    minimap: { enabled: false },
                    fontSize: 14,
                    lineNumbers: 'on',
                    scrollBeyondLastLine: false,
                    automaticLayout: true,
                    wordWrap: 'off',
                  }}
                />
              )}
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="footer">
        <p>Powered by AI • Running locally on Mac M4</p>
      </footer>
    </div>
  );
}

export default App;
