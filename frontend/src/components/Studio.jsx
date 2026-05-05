import { useState } from 'react'
import InputPanel from './InputPanel'
import Pipeline from './Pipeline'
import OutputPanel from './OutputPanel'
import styles from './Studio.module.css'
import { runPipeline } from '../lib/api'

const EXAMPLES = [
  'AI tools transforming small business productivity',
  'The future of remote work post-2025',
  'Sustainable investing for first-time investors',
  'How developers can learn machine learning fast',
  'Marketing strategies that actually work in 2025',
  'Mental health practices for startup founders',
]

export default function Studio() {
  const [prompt, setPrompt] = useState('')
  const [tone, setTone] = useState('Authoritative')
  const [audience, setAudience] = useState('Professionals')
  const [length, setLength] = useState('standard')
  const [activeStep, setActiveStep] = useState(null)
  const [doneSteps, setDoneSteps] = useState([])
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const steps = ['planner', 'research', 'audience', 'writer', 'optimizer']

  async function generate() {
    if (!prompt.trim()) { setError('Please enter a topic or goal.'); return }

    setError(null)
    setResult(null)
    setLoading(true)
    setDoneSteps([])
    setActiveStep('planner')

    function onStep(step) {
      const idx = steps.indexOf(step)
      setActiveStep(step)
      setDoneSteps(steps.slice(0, idx))
    }

    try {
      const data = await runPipeline({ goal: prompt, tone, audience, length }, onStep)
      setActiveStep(null)
      setDoneSteps([...steps])
      setResult(data)
    } catch (err) {
      setError(err.message)
      setActiveStep(null)
      setDoneSteps([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className={styles.main}>
      {/* Hero */}
      <section className={styles.hero}>
        <div className={styles.heroRule} />
        <div className={styles.heroContent}>
          <p className={styles.heroLabel}>6-Agent Pipeline · Powered by Claude</p>
          <h1 className={styles.heroTitle}>
            From prompt to<br />
            <em>publish-ready</em><br />
            in seconds.
          </h1>
          <p className={styles.heroSub}>
            Type any topic or goal. The AI pipeline writes your newsletter,
            social posts, and complete content strategy.
          </p>
        </div>
        <div className={styles.heroRule} />
      </section>

      {/* Input */}
      <InputPanel
        prompt={prompt}
        setPrompt={setPrompt}
        tone={tone}
        setTone={setTone}
        audience={audience}
        setAudience={setAudience}
        length={length}
        setLength={setLength}
        examples={EXAMPLES}
        onGenerate={generate}
        loading={loading}
      />

      {/* Pipeline */}
      <Pipeline steps={steps} activeStep={activeStep} doneSteps={doneSteps} />

      {/* Error */}
      {error && (
        <div className={styles.error}>
          <span className={styles.errorLabel}>Error</span>
          {error}
        </div>
      )}

      {/* Output */}
      {result && <OutputPanel result={result} />}
    </main>
  )
}
