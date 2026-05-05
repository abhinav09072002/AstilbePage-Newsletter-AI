import { useState } from 'react'
import NewsletterView from './NewsletterView'
import SocialView from './SocialView'
import StrategyView from './StrategyView'
import styles from './OutputPanel.module.css'

const TABS = [
  { id: 'newsletter', label: 'Newsletter' },
  { id: 'social', label: 'Social Media' },
  { id: 'strategy', label: 'Strategy' },
]

export default function OutputPanel({ result }) {
  const [activeTab, setActiveTab] = useState('newsletter')

  return (
    <section className={styles.panel}>
      {/* Tab bar */}
      <div className={styles.tabBar}>
        <div className={styles.tabList}>
          {TABS.map(tab => (
            <button
              key={tab.id}
              className={`${styles.tab} ${activeTab === tab.id ? styles.tabActive : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <div className={styles.tabMeta}>
          <span className={styles.tabMetaItem}>
            Topic: <em>{result.topic?.topic}</em>
          </span>
          <span className={styles.tabMetaItem}>
            Audience: <em>{result.audience?.audience_type}</em>
          </span>
          <span className={styles.tabMetaItem}>
            Tone: <em>{result.plan?.tone}</em>
          </span>
        </div>
      </div>

      {/* Tab content */}
      <div className={styles.content}>
        {activeTab === 'newsletter' && <NewsletterView result={result} />}
        {activeTab === 'social' && <SocialView result={result} />}
        {activeTab === 'strategy' && <StrategyView result={result} />}
      </div>
    </section>
  )
}
