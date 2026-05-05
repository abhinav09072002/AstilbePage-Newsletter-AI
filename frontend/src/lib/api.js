// api.js — calls the FastAPI backend SSE stream
// No API key needed in the browser; key lives in the backend.

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

/**
 * runPipeline — streams the 6-agent pipeline via SSE.
 *
 * @param {object} params  { goal, tone, audience, length }
 * @param {function} onStep  called with (stepName) as each agent activates
 * @returns {Promise<object>}  final result object
 */
export async function runPipeline({ goal, tone, audience, length }, onStep) {
  const response = await fetch(`${BACKEND_URL}/run/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ goal, tone, audience, length }),
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(`Backend error ${response.status}: ${text}`)
  }

  return new Promise((resolve, reject) => {
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    function processChunk(chunk) {
      buffer += chunk
      const blocks = buffer.split('\n\n')
      buffer = blocks.pop() // keep incomplete block

      for (const block of blocks) {
        if (!block.trim()) continue
        const lines = block.split('\n')
        let eventType = 'message'
        let data = null

        for (const line of lines) {
          if (line.startsWith('event: ')) eventType = line.slice(7).trim()
          if (line.startsWith('data: ')) {
            try { data = JSON.parse(line.slice(6)) } catch {}
          }
        }

        if (!data) continue

        if (eventType === 'step') {
          if (data.status === 'active' && onStep) {
            onStep(data.step)
          }
        } else if (eventType === 'result') {
          resolve(data)
        } else if (eventType === 'error') {
          reject(new Error(data.message || 'Pipeline error'))
        }
      }
    }

    async function pump() {
      try {
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          processChunk(decoder.decode(value, { stream: true }))
        }
      } catch (err) {
        reject(err)
      }
    }

    pump()
  })
}
