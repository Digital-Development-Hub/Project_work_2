import React, { useState } from 'react'
import axios from 'axios'

const BACKEND_URL = 'http://localhost:8000/validate'

const SAMPLE_CUSTOMER = `name: "John Doe  ", phone: "(555) 123 -4567", age: "25 years", salary: "$50,000/yr", email: "john@example.com"
name: "Jane Smith", phone: "555.987.6543", age: "thirty", salary: "45k", email: "jane@sample.com"`

const SAMPLE_PRODUCT = `name: "iPhone 15 Pro", price: "$999", category: "Smartphone", stock: "50 units"
name: "MacBook Air", price: "1249 dollars", category: "Laptop", stock: "20 pcs"`

const SAMPLE_EMPLOYEE = `name: "Alice Johnson", emp_id: "EMP001", department: "Engineering", salary: "$120,000"
name: "Bob Lee", emp_id: "EMP002", department: "HR", salary: "90000 USD"`

function App() {
  const [dataType, setDataType] = useState('customer')
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const loadSample = () => {
    if (dataType === 'customer') setInput(SAMPLE_CUSTOMER)
    else if (dataType === 'product') setInput(SAMPLE_PRODUCT)
    else setInput(SAMPLE_EMPLOYEE)
  }

  const handleValidate = async () => {
    if (!input.trim()) {
      setError('Please enter or load some data first.')
      return
    }
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const res = await axios.post(BACKEND_URL, {
        data: input,
        data_type: dataType,
        max_iterations: 5,
      })
      setResult(res.data)
    } catch (err) {
      console.error(err)
      const msg =
        err?.response?.data?.detail ||
        err?.message ||
        'Validation failed. Check backend logs.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  const renderIterations = () => {
    if (!result || !result.iterations || !result.iterations.length) return null

    return result.iterations.map((it, idx) => (
      <div
        key={idx}
        className="border border-slate-200 rounded-xl p-3 mb-2 bg-slate-50"
      >
        <div className="flex items-center justify-between mb-1 text-sm">
          <span className="font-semibold text-slate-800">
            Iteration {it.iteration}
          </span>
          <span
            className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${
              it.status === 'success'
                ? 'bg-emerald-100 text-emerald-700'
                : 'bg-amber-100 text-amber-700'
            }`}
          >
            {it.status.toUpperCase()}
          </span>
        </div>
        {it.errors && it.errors.length > 0 && (
          <div className="bg-rose-50 border border-rose-100 rounded-lg px-2.5 py-2 mt-1">
            <p className="text-[12px] font-semibold text-rose-700 mb-1">
              Errors:
            </p>
            <ul className="list-disc list-inside text-[12px] text-rose-800 space-y-0.5">
              {it.errors.map((e, i) => (
                <li key={i}>
                  <span className="font-semibold">{e.field}</span>: {e.message}{' '}
                  <span className="opacity-75">
                    (value={String(e.value)})
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    ))
  }

  return (
    <div className="min-h-screen flex items-start justify-center px-4 py-8">
      <div className="w-full max-w-5xl bg-white/90 backdrop-blur-xl shadow-2xl rounded-3xl px-6 py-6 sm:px-8 sm:py-8">
        {/* Header */}
        <header className="text-center mb-6">
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 mb-2">
            Self-Correcting Data Validation Agent
          </h1>
          <p className="text-sm sm:text-base text-slate-600 max-w-2xl mx-auto">
            Paste messy data and let the agent iteratively fix types, formats,
            and schema violations using a LangGraph-powered loop.
          </p>
        </header>

        {/* Controls */}
        <section className="grid grid-cols-1 sm:grid-cols-[minmax(0,1fr)_auto] gap-3 mb-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Data Type
            </label>
            <select
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
              value={dataType}
              onChange={(e) => setDataType(e.target.value)}
            >
              <option value="customer">Customer</option>
              <option value="product">Product</option>
              <option value="employee">Employee</option>
            </select>
          </div>
          <div className="flex sm:items-end">
            <button
              type="button"
              className="w-full sm:w-auto rounded-xl bg-slate-200 hover:bg-slate-300 text-slate-900 font-semibold text-sm px-4 py-2 transition-colors"
              onClick={loadSample}
            >
              Load Sample Data
            </button>
          </div>
        </section>

        {/* Input */}
        <section className="mb-4">
          <label className="block text-xs font-semibold text-slate-700 mb-1">
            Input Data
          </label>
          <textarea
            className="w-full min-h-[140px] rounded-2xl border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 resize-y"
            placeholder='Example: name: "John Doe  ", phone: "(555)...", age: "25 years", salary: "$50,000/yr"'
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
        </section>

        {/* Action Button */}
        <div className="mb-4">
          <button
            type="button"
            onClick={handleValidate}
            disabled={loading}
            className="w-full inline-flex items-center justify-center rounded-2xl bg-gradient-to-r from-indigo-600 to-purple-600 px-4 py-3 text-sm font-semibold text-white shadow-md hover:from-indigo-700 hover:to-purple-700 disabled:opacity-60 disabled:cursor-not-allowed transition-all"
          >
            {loading ? '🧠 Self-correcting…' : '🚀 Validate & Clean'}
          </button>
        </div>

        {/* Error box */}
        {error && (
          <div className="mb-4 rounded-2xl border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
            ⚠ {error}
          </div>
        )}

        {/* Results */}
        {result && (
          <section className="mt-4 grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* Left: Metrics + final data */}
            <div>
              <div className="rounded-2xl bg-gradient-to-r from-emerald-500 to-lime-500 px-4 py-3 text-sm text-emerald-50 mb-3 shadow-md">
                <div className="flex items-center justify-between">
                  <span className="font-semibold">
                    {result.success
                      ? '✅ Validation Successful'
                      : '⚠ Validation Not Fully Successful'}
                  </span>
                  <span className="text-[11px] bg-emerald-700/40 px-2 py-0.5 rounded-full">
                    {result.success_rate?.toFixed?.(1) ?? result.success_rate}%
                    &nbsp;success
                  </span>
                </div>
                <div className="mt-2 flex flex-wrap gap-2 text-[12px]">
                  <span className="bg-emerald-700/40 px-2 py-0.5 rounded-full">
                    Iterations: {result.total_iterations}
                  </span>
                </div>
              </div>

              <h3 className="text-sm font-semibold text-slate-800 mb-1">
                🎯 Final Clean Data
              </h3>
              <pre className="bg-slate-900 text-slate-50 text-xs rounded-2xl px-3 py-3 max-h-80 overflow-auto shadow-inner">
                {result.final_data
                  ? JSON.stringify(result.final_data, null, 2)
                  : '// No fully valid record. See iteration errors.'}
              </pre>
            </div>

            {/* Right: Iteration history */}
            <div>
              <h3 className="text-sm font-semibold text-slate-800 mb-1">
                📊 Iteration History
              </h3>
              <div className="max-h-80 overflow-auto pr-1">
                {renderIterations()}
              </div>
            </div>
          </section>
        )}
      </div>
    </div>
  )
}

export default App
