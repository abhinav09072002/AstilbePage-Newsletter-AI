import styles from './Pipeline.module.css'

const STEP_META = {
  planner:   { label: 'Planner',   desc: 'Content strategy' },
  research:  { label: 'Research',  desc: 'Trend analysis' },
  audience:  { label: 'Audience',  desc: 'Segment matching' },
  writer:    { label: 'Writer',    desc: 'Content creation' },
  optimizer: { label: 'Optimizer', desc: 'Score & refine' },
}

export default function Pipeline({ steps, activeStep, doneSteps }) {
  const isActive = activeStep !== null

  return (
    <div className={`${styles.pipeline} ${isActive ? styles.running : ''}`}>
      <span className={styles.pipeLabel}>Pipeline</span>
      <div className={styles.steps}>
        {steps.map((step, i) => {
          const isDone = doneSteps.includes(step)
          const isCurrent = activeStep === step
          return (
            <div key={step} className={styles.stepWrap}>
              <div
                className={`${styles.step} ${isDone ? styles.done : ''} ${isCurrent ? styles.active : ''}`}
              >
                <div className={styles.stepIndex}>{String(i + 1).padStart(2, '0')}</div>
                <div className={styles.stepInfo}>
                  <div className={styles.stepLabel}>{STEP_META[step].label}</div>
                  <div className={styles.stepDesc}>{STEP_META[step].desc}</div>
                </div>
                {isCurrent && <div className={styles.stepBar} />}
                {isDone && <div className={styles.stepDone}>✓</div>}
              </div>
              {i < steps.length - 1 && (
                <div className={`${styles.arrow} ${isDone ? styles.arrowDone : ''}`}>→</div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
