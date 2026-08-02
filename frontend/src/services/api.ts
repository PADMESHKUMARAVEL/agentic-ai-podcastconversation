/**
 * API service layer — wraps all backend calls and SSE streaming.
 *
 * All HTTP calls go through the axios instance here.
 * SSE streaming uses the native EventSource API with a fetch-based fallback.
 */

import axios from 'axios';
import type { Session, SessionDetail, ModelConfig, StreamEvent } from '../types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// ---------------------------------------------------------------------------
// Axios client
// ---------------------------------------------------------------------------
export const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30_000,
});

// ---------------------------------------------------------------------------
// Sessions
// ---------------------------------------------------------------------------
export const createSession = async (title = 'New Chat'): Promise<Session> => {
  const { data } = await api.post<Session>('/new-session', { title });
  return data;
};

export const fetchSessions = async (): Promise<Session[]> => {
  const { data } = await api.get<{ sessions: Session[]; total: number }>('/sessions');
  return data.sessions;
};

export const fetchSession = async (sessionId: string): Promise<SessionDetail> => {
  const { data } = await api.get<SessionDetail>(`/session/${sessionId}`);
  return data;
};

export const deleteSession = async (sessionId: string): Promise<void> => {
  await api.delete(`/session/${sessionId}`);
};

// ---------------------------------------------------------------------------
// Model config
// ---------------------------------------------------------------------------
export const fetchModelConfig = async (): Promise<ModelConfig> => {
  const { data } = await api.get<ModelConfig>('/config/model');
  return data;
};

export const updateModelConfig = async (
  provider: string,
  modelName: string,
): Promise<ModelConfig> => {
  const { data } = await api.post<ModelConfig>('/config/model', {
    provider,
    model_name: modelName,
  });
  return data;
};

// ---------------------------------------------------------------------------
// Chat streaming via fetch + ReadableStream
// ---------------------------------------------------------------------------

/**
 * Send a chat message and stream the response via SSE.
 *
 * Uses fetch() instead of EventSource because POST+body isn't supported
 * by the native EventSource API.
 *
 * @param sessionId - Active session ID
 * @param message   - User message text
 * @param onToken   - Called for each streamed token
 * @param onDone    - Called when streaming completes with final metadata
 * @param onError   - Called on network or server error
 */
export const streamChat = async (
  sessionId: string,
  message: string,
  onToken: (token: string) => void,
  onDone: (event: StreamEvent) => void,
  onError: (error: string) => void,
  signal?: AbortSignal,
): Promise<void> => {
  let response: Response;

  try {
    response = await fetch(`${BASE_URL}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, message }),
      signal,
    });
  } catch (err: any) {
    onError(err?.message || 'Failed to connect to server');
    return;
  }

  if (!response.ok) {
    onError(`Server error: ${response.status} ${response.statusText}`);
    return;
  }

  const reader = response.body?.getReader();
  if (!reader) {
    onError('No response body');
    return;
  }

  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      // Parse SSE lines
      const lines = buffer.split('\n');
      buffer = lines.pop() || ''; // Keep incomplete last line

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6).trim();
          if (!jsonStr) continue;

          try {
            const event: StreamEvent = JSON.parse(jsonStr);

            if (event.error) {
              onError(event.error);
              return;
            }
            if (event.token) {
              onToken(event.token);
            }
            if (event.done) {
              onDone(event);
              return;
            }
          } catch {
            // Ignore malformed SSE frames
          }
        }
      }
    }
  } finally {
    reader.releaseLock();
  }
};

// ---------------------------------------------------------------------------
// Health
// ---------------------------------------------------------------------------
export const fetchHealth = async () => {
  const { data } = await api.get('/health');
  return data;
};
