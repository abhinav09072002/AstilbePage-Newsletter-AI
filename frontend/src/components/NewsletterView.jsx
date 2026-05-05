import styles from './NewsletterView.module.css'

export default function NewsletterView({ result }) {
  const { content, scores } = result
  const nl = content?.newsletter || {}

  return (
    <div className={styles.wrap}>
      {/* Newsletter card */}
      <div className={styles.card}>
        {/* Masthead */}
        <div className={styles.masthead}>
          <div className={styles.mastheadRule} />
          <div className={styles.mastheadContent}>
            <span className={styles.issueTag}>Issue · AI Studio</span>
            <h2 className={styles.nlTitle}>{nl.title}</h2>
            <p className={styles.nlSubtitle}>{nl.subtitle}</p>
          </div>
          <div className={styles.mastheadRule} />
        </div>

        {/* Body */}
        <div className={styles.body}>
          <Section label="Opening Hook">
            <p className={styles.bodyText}>{nl.hook}</p>
          </Section>

          <Section label="Main Story">
            <p className={styles.bodyText}>{nl.body}</p>
          </Section>

          <Section label="Key Insight">
            <blockquote className={styles.insight}>{nl.insight}</blockquote>
          </Section>

          <Section label="Actionable Tip">
            <p className={styles.bodyText}>{nl.tip}</p>
          </Section>

          <Section label="Call to Action">
            <div className={styles.cta}>{nl.cta}</div>
          </Section>

          {/* Scores */}
          <div className={styles.scores}>
            <ScoreItem value={scores?.curiosity_score} label="Curiosity" unit="%" />
            <ScoreItem value={scores?.clarity_score} label="Clarity" unit="%" />
            <ScoreItem value={scores?.virality_score} label="Virality" unit="%" />
            <ScoreItem value={scores?.grade} label="Grade" />
          </div>
        </div>
      </div>
    </div>
  )
}

function Section({ label, children }) {
  return (
    <div style={{ marginBottom: 28 }}>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        marginBottom: 10
      }}>
        <span style={{
          fontFamily: 'var(--font-mono)',
          fontSize: 9,
          textTransform: 'uppercase',
          letterSpacing: '2px',
          color: 'var(--gray-300)',
        }}>{label}</span>
        <div style={{ flex: 1, height: 1, background: 'var(--gray-100)' }} />
      </div>
      {children}
    </div>
  )
}

function ScoreItem({ value, label, unit = '' }) {
  return (
    <div style={{ textAlign: 'center', flex: 1 }}>
      <div style={{
        fontFamily: 'var(--font-serif)',
        fontSize: 36,
        fontWeight: 800,
        lineHeight: 1,
        letterSpacing: -1,
      }}>
        {value != null ? `${value}${unit}` : '—'}
      </div>
      <div style={{
        fontFamily: 'var(--font-mono)',
        fontSize: 9,
        textTransform: 'uppercase',
        letterSpacing: '2px',
        color: 'var(--gray-500)',
        marginTop: 6,
      }}>{label}</div>
    </div>
  )
}
