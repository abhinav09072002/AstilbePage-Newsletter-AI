import styles from './InputPanel.module.css'

export default function InputPanel({
  prompt, setPrompt, tone, setTone, audience, setAudience,
  length, setLength, examples, onGenerate, loading
}) {
  function handleKey(e) {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') onGenerate()
  }

  return (
    <section className={styles.panel}>
      {/* Example chips */}
      <div className={styles.chipsRow}>
        <span className={styles.chipsLabel}>Examples</span>
        <div className={styles.chips}>
          {examples.map((ex, i) => (
            <button key={i} className={styles.chip} onClick={() => setPrompt(ex)}>
              {ex}
            </button>
          ))}
        </div>
      </div>

      {/* Prompt textarea */}
      <div className={styles.promptWrap}>
        <label className={styles.promptLabel}>
          <span className={styles.labelNum}>01</span>
          Your Prompt
        </label>
        <textarea
          className={styles.textarea}
          value={prompt}
          onChange={e => setPrompt(e.target.value)}
          onKeyDown={handleKey}
          placeholder="e.g. Write a newsletter about AI tools for small business owners who are overwhelmed by tech..."
          rows={4}
        />
      </div>

      {/* Controls row */}
      <div className={styles.controlsRow}>
        <div className={styles.selectGroup}>
          <span className={styles.selectLabel}>
            <span className={styles.labelNum}>02</span>Tone
          </span>
          <select className={styles.select} value={tone} onChange={e => setTone(e.target.value)}>
            <option>Authoritative</option>
            <option>Friendly</option>
            <option>Analytical</option>
            <option>Inspirational</option>
            <option>Conversational</option>
          </select>
        </div>

        <div className={styles.selectGroup}>
          <span className={styles.selectLabel}>
            <span className={styles.labelNum}>03</span>Audience
          </span>
          <select className={styles.select} value={audience} onChange={e => setAudience(e.target.value)}>
            <option>Professionals</option>
            <option>Founders & Entrepreneurs</option>
            <option>Developers</option>
            <option>Marketers</option>
            <option>General Readers</option>
            <option>Executives</option>
          </select>
        </div>

        <div className={styles.selectGroup}>
          <span className={styles.selectLabel}>
            <span className={styles.labelNum}>04</span>Length
          </span>
          <select className={styles.select} value={length} onChange={e => setLength(e.target.value)}>
            <option value="concise">Concise (300 words)</option>
            <option value="standard">Standard (600 words)</option>
            <option value="long">Long-form (900 words)</option>
          </select>
        </div>

        <button
          className={styles.generateBtn}
          onClick={onGenerate}
          disabled={loading}
        >
          {loading ? (
            <span className={styles.loadingText}>
              <span className={styles.spinner} />
              Generating
            </span>
          ) : (
            <>Generate <span className={styles.shortcut}>⌘↵</span></>
          )}
        </button>
      </div>
    </section>
  )
}
