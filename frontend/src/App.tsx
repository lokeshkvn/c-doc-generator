import { FormEvent, useMemo, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './App.css'

type FunctionDoc = {
  name: string
  signature: string
  extracted_comment?: string
  generated_doc?: string
  error?: string
}

const API_URL = 'http://localhost:8000/generate'

function App() {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [results, setResults] = useState<FunctionDoc[]>([])

  const handleFileChange = (files: FileList | null) => {
    if (!files) {
      setSelectedFiles([])
      return
    }
    setSelectedFiles(Array.from(files))
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setResults([])

    if (selectedFiles.length === 0) {
      setError('Select at least one C/C++ file.')
      return
    }

    const formData = new FormData()
    selectedFiles.forEach((file) => formData.append('files', file))

    setIsLoading(true)
    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        let message = `Request failed (${response.status})`
        try {
          const data = await response.json()
          if (data?.detail) {
            message = Array.isArray(data.detail)
              ? data.detail.map((d: { msg?: string }) => d.msg).join(', ')
              : data.detail
          }
        } catch {
          /* ignore JSON parse errors */
        }
        throw new Error(message)
      }

      const data = await response.json()
      setResults(Array.isArray(data?.functions) ? data.functions : [])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="app">
      <header>
        <div>
          <p className="eyebrow">C/C++ Doc Generator</p>
          <h1>Generate docs from your source files</h1>
          <p className="muted">
            Upload one or more C/C++ files (.c, .cpp, .h, .hpp). We will extract
            functions and generate documentation.
          </p>
        </div>
      </header>

      <main>
        <section className="card">
          <form onSubmit={handleSubmit} className="form">
            <div className="form-group">
              <label htmlFor="file">Source files</label>
              <input
                id="file"
                type="file"
                multiple
                accept=".c,.cpp,.h,.hpp"
                onChange={(e) => handleFileChange(e.target.files)}
              />
              {selectedFiles.length > 0 && (
                <p className="muted small">
                  {selectedFiles.length} file
                  {selectedFiles.length > 1 ? 's' : ''} selected
                </p>
              )}
            </div>

            {error && <div className="error">{error}</div>}

            <button type="submit" disabled={isLoading}>
              {isLoading ? 'Generating…' : 'Generate docs'}
            </button>
          </form>
        </section>

        <section className="results card">
          <div className="results-header">
            <h2>Results</h2>
            <p className="muted small">
              {results.length === 0
                ? 'No results yet.'
                : `${results.length} function${results.length > 1 ? 's' : ''} found.`}
            </p>
          </div>

          {results.length === 0 ? (
            <div className="empty-state">
              <p className="muted">
                Run a request to see generated docs for your functions.
              </p>
            </div>
          ) : (
            <div className="grid">
              {results.map((fn) => (
                <article key={fn.signature} className="result-card">
                  <div className="result-heading">
                    <h3>{fn.name}</h3>
                    <p className="signature">{fn.signature}</p>
                  </div>
                  {fn.extracted_comment && (
                    <div className="block">
                      <p className="label">Extracted comment</p>
                      <p className="muted">{fn.extracted_comment}</p>
                    </div>
                  )}
                  {fn.generated_doc && (
                    <div className="block">
                      <p className="label">Generated doc</p>
                      <div className="markdown">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            code({ inline, className, children, ...props }) {
                              const language = className?.replace('language-', '')
                              return inline ? (
                                <code className="inline-code" {...props}>
                                  {children}
                                </code>
                              ) : (
                                <pre className="code-block" data-lang={language}>
                                  <code {...props}>{children}</code>
                                </pre>
                              )
                            },
                          }}
                        >
                          {fn.generated_doc}
                        </ReactMarkdown>
                      </div>
                    </div>
                  )}
                  {fn.error && (
                    <div className="error inline">
                      <p className="label">Error</p>
                      <p>{fn.error}</p>
                    </div>
                  )}
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
