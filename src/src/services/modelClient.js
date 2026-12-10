import axios from 'axios'

const MODEL_URL = process.env.MODEL_SERVICE_URL

// GPT-355M on CPU can be slow; don't hang forever.
const MODEL_TIMEOUT_MS = Number(process.env.MODEL_TIMEOUT_MS) || 180000

/**
 * Builds a short text context from recent messages so the model
 * understands follow-up questions.
 */
export function buildContext(messages, maxMessages = 6) {
  return messages
    .slice(-maxMessages)
    .map((m) => `${m.role === 'user' ? 'User' : 'Assistant'}: ${m.text}`)
    .join('\n')
}

function serviceError(message) {
  const err = new Error(message)
  err.status = 502
  return err
}

/**
 * getRecommendation — calls the Python model service (serve.py)
 * running on MODEL_SERVICE_URL.
 */
export async function getRecommendation({ query, context }) {
  if (!MODEL_URL) {
    throw serviceError('MODEL_SERVICE_URL is not set in .env')
  }

  try {
    const { data } = await axios.post(
      `${MODEL_URL}/predict`,
      { query, context },
      { timeout: MODEL_TIMEOUT_MS }
    )

    const summary = String(data?.summary || '').trim()
    if (!summary) throw new Error('Model service returned an empty summary')

    return {
      summary,
      standards: Array.isArray(data?.standards) ? data.standards : [],
    }
  } catch (err) {
    console.error('Model service call failed:', err.message)
    throw serviceError(
      err.code === 'ECONNABORTED'
        ? 'The model took too long to respond. Please try again.'
        : 'Recommendation service unavailable. Is serve.py running on port 8000?'
    )
  }
}