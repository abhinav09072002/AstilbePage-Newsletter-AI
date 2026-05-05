import styles from './StrategyView.module.css'

export default function StrategyView({ result }) {
  const { scores, plan } = result

  return (
    <div className={styles.wrap}>

      {/* Why it works */}
      <StrategyBlock index="01" title="Why This Works">
        <p className={styles.bodyText}>{scores?.why_it_works}</p>
      </StrategyBlock>

      {/* Subject lines */}
      <StrategyBlock index="02" title="Subject Line Options">
        <div className={styles.subjectLines}>
          {(scores?.subject_lines || []).map((line, i) => (
            <div key={i} className={styles.subjectLine}>
              <span className={styles.subjectIdx}>{String.fromCharCode(65 + i)}</span>
              <span>{line}</span>
            </div>
          ))}
        </div>
      </StrategyBlock>

      {/* Best send time */}
      <StrategyBlock index="03" title="Best Send Time">
        <p className={styles.bodyText}>{scores?.best_send_time}</p>
      </StrategyBlock>

      {/* KPIs */}
      <StrategyBlock index="04" title="KPIs to Track">
        <p className={styles.bodyText}>{scores?.kpis}</p>
      </StrategyBlock>

      {/* Next topics */}
      <StrategyBlock index="05" title="Follow-up Topics">
        <div className={styles.nextTopics}>
          {(scores?.next_topics || []).map((topic, i) => (
            <div key={i} className={styles.nextTopic}>
              <span className={styles.topicNum}>{i + 1}</span>
              <span>{topic}</span>
            </div>
          ))}
        </div>
      </StrategyBlock>

      {/* Strategy summary */}
      <StrategyBlock index="06" title="Campaign Strategy">
        <p className={styles.bodyText}>{plan?.strategy_summary}</p>
        <div className={styles.planMeta}>
          <PlanTag label="Tone" value={plan?.tone} />
          <PlanTag label="Cadence" value={plan?.cadence} />
          <PlanTag label="Target" value={plan?.target_audience} />
        </div>
      </StrategyBlock>

    </div>
  )
}

function StrategyBlock({ index, title, children }) {
  return (
    <div className={styles.block}>
      <div className={styles.blockHeader}>
        <span className={styles.blockIndex}>{index}</span>
        <h3 className={styles.blockTitle}>{title}</h3>
      </div>
      <div className={styles.blockContent}>{children}</div>
    </div>
  )
}

function PlanTag({ label, value }) {
  if (!value) return null
  return (
    <div className={styles.planTag}>
      <span className={styles.planTagLabel}>{label}</span>
      <span className={styles.planTagValue}>{value}</span>
    </div>
  )
}
