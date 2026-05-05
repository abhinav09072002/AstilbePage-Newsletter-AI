import { useState } from 'react'
import styles from './SocialView.module.css'

export default function SocialView({ result }) {
  const { content } = result
  const linkedin = content?.linkedin || ''
  const twitter = content?.twitter || ''

  return (
    <div className={styles.wrap}>
      <SocialCard
        platform="LinkedIn"
        platformLabel="LI"
        content={linkedin}
        copyId="linkedin"
      />
      <SocialCard
        platform="Twitter / X Thread"
        platformLabel="X"
        content={twitter}
        copyId="twitter"
      />
    </div>
  )
}

function SocialCard({ platform, platformLabel, content, copyId }) {
  const [copied, setCopied] = useState(false)

  function copy() {
    navigator.clipboard.writeText(content).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  return (
    <div className={styles.card}>
      <div className={styles.cardHeader}>
        <div className={styles.platformTag}>
          <span className={styles.platformBadge}>{platformLabel}</span>
          <span className={styles.platformName}>{platform}</span>
        </div>
        <button className={styles.copyBtn} onClick={copy}>
          {copied ? 'Copied ✓' : 'Copy'}
        </button>
      </div>
      <div className={styles.cardContent}>
        <p className={styles.contentText}>{content}</p>
      </div>
    </div>
  )
}
