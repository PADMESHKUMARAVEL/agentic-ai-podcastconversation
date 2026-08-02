/**
 * useChat hook — manages all chat state for a single session.
 *
 * Responsibilities:
 *  - Maintains the messages array for the current session
 *  - Manages streaming state (isStreaming, currentStreamingContent)
 *  - Handles abort/stop
 *  - Exposes sendMessage(), loadSession(), stopStreaming()
 */

import { useState, useCallback, useRef } from 'react';
import type { Message, Artifact, StreamEvent } from '../types';
import { streamChat, fetchSession } from '../services/api';

interface ChatState {
  messages: Message[];
  isStreaming: boolean;
  streamingContent: string;
  activeArtifact: Artifact | null;
  error: string | null;
}

interface UseChatReturn extends ChatState {
  sendMessage: (sessionId: string, text: string) => Promise<void>;
  loadSession: (sessionId: string) => Promise<void>;
  stopStreaming: () => void;
  clearError: () => void;
  setActiveArtifact: (artifact: Artifact | null) => void;
}

export function useChat(): UseChatReturn {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingContent, setStreamingContent] = useState('');
  const [activeArtifact, setActiveArtifact] = useState<Artifact | null>(null);
  const [error, setError] = useState<string | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);

  // -----------------------------------------------------------------------
  // Load an existing session (on session switch)
  // -----------------------------------------------------------------------
  const loadSession = useCallback(async (sessionId: string) => {
    try {
      const sessionDetail = await fetchSession(sessionId);
      setMessages(sessionDetail.messages);
      setStreamingContent('');
      setError(null);

      // Set most recent artifact as active
      const lastArtifact = [...sessionDetail.messages]
        .reverse()
        .find((m) => m.artifact)?.artifact;
      setActiveArtifact(lastArtifact || null);
    } catch (err: any) {
      setError(err?.message || 'Failed to load session');
    }
  }, []);

  // -----------------------------------------------------------------------
  // Send a message and stream the response
  // -----------------------------------------------------------------------
  const sendMessage = useCallback(async (sessionId: string, text: string) => {
    if (isStreaming) return;

    // Optimistically add the user message
    const userMessage: Message = {
      id: `temp-${Date.now()}`,
      session_id: sessionId,
      role: 'user',
      content: text,
      intent: null,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Set up streaming state
    setIsStreaming(true);
    setStreamingContent('');
    setError(null);

    // Create abort controller for stop button
    abortControllerRef.current = new AbortController();

    let accumulated = '';

    await streamChat(
      sessionId,
      text,
      // onToken
      (token: string) => {
        accumulated += token;
        setStreamingContent(accumulated);
      },
      // onDone
      (event: StreamEvent) => {
        // Replace streaming content with the persisted message
        const assistantMessage: Message = {
          id: event.message_id || `assistant-${Date.now()}`,
          session_id: sessionId,
          role: 'assistant',
          content: accumulated,
          intent: event.intent || null,
          created_at: new Date().toISOString(),
          artifact: null, // Artifact content fetched separately if needed
        };

        // If an artifact was generated, we'll fetch it via session reload
        // For now, show the accumulated content
        setMessages((prev) => [...prev, assistantMessage]);
        setStreamingContent('');
        setIsStreaming(false);

        // If artifact was generated, reload session to get full artifact
        if (event.artifact) {
          fetchSession(sessionId).then((detail) => {
            setMessages(detail.messages);
            const lastArtifact = [...detail.messages]
              .reverse()
              .find((m) => m.artifact)?.artifact;
            if (lastArtifact) setActiveArtifact(lastArtifact);
          });
        }
      },
      // onError
      (errMsg: string) => {
        setError(errMsg);
        setStreamingContent('');
        setIsStreaming(false);
      },
      abortControllerRef.current.signal,
    );
  }, [isStreaming]);

  // -----------------------------------------------------------------------
  // Stop streaming (abort the fetch)
  // -----------------------------------------------------------------------
  const stopStreaming = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsStreaming(false);
      if (streamingContent) {
        const stoppedMessage: Message = {
          id: `stopped-${Date.now()}`,
          session_id: '',
          role: 'assistant',
          content: streamingContent + ' [Stopped]',
          intent: null,
          created_at: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, stoppedMessage]);
      }
      setStreamingContent('');
    }
  }, [streamingContent]);

  const clearError = useCallback(() => setError(null), []);

  return {
    messages,
    isStreaming,
    streamingContent,
    activeArtifact,
    error,
    sendMessage,
    loadSession,
    stopStreaming,
    clearError,
    setActiveArtifact,
  };
}
