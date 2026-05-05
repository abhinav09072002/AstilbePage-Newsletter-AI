import styles from './Header.module.css'

export default function Header() {
  return (
    <header className={styles.header}>
      <div className={styles.inner}>
        {/* Left: Wordmark */}
        <div className={styles.wordmark}>
          <span className={styles.wordmarkMain}>Newsletter</span>
          <span className={styles.wordmarkSub}>AI Studio</span>
        </div>

        {/* Center: Nav */}
        <nav className={styles.nav}>
          <span className={styles.navItem}>Studio</span>
          <span className={styles.dot}>·</span>
          <span className={styles.navItem}>Pipeline</span>
          <span className={styles.dot}>·</span>
          <span className={styles.navItem}>Strategy</span>
        </nav>

        {/* Right: Model badge */}
        <div className={styles.keyArea}>
          <span className={styles.keyBtn}>
            <span className={styles.keyDot} />
            Claude Sonnet · 6 Agents
          </span>
        </div>
      </div>
    </header>
  )
}
