/**
 * Sidebar — session history, new chat button, and model selector.
 */

import { useState, useEffect } from 'react';
import { PlusIcon, TrashIcon, MessageSquareIcon, BrainCircuitIcon, ChevronDownIcon } from 'lucide-react';
import type { Session, ModelConfig } from '../types';
import { fetchSessions, createSession, deleteSession, fetchModelConfig, updateModelConfig } from '../services/api';
import { cn } from '../lib/utils';

interface SidebarProps {
  activeSessionId: string | null;
  onSessionSelect: (session: Session) => void;
  onNewSession: (session: Session) => void;
}

export function Sidebar({ activeSessionId, onSessionSelect, onNewSession }: SidebarProps) {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [modelConfig, setModelConfig] = useState<ModelConfig | null>(null);
  const [isModelOpen, setIsModelOpen] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  useEffect(() => {
    loadSessions();
    loadModelConfig();
  }, []);

  const loadSessions = async () => {
    try {
      const data = await fetchSessions();
      setSessions(data);
    } catch {
      // Silent fail — show empty state
    }
  };

  const loadModelConfig = async () => {
    try {
      const config = await fetchModelConfig();
      setModelConfig(config);
    } catch {
      setModelConfig({ provider: 'ollama', model_name: 'llama3.2:3b' });
    }
  };

  const handleNewChat = async () => {
    if (isCreating) return;
    setIsCreating(true);
    try {
      const session = await createSession();
      setSessions((prev) => [session, ...prev]);
      onNewSession(session);
    } catch (err) {
      console.error('Failed to create session:', err);
    } finally {
      setIsCreating(false);
    }
  };

  const handleDeleteSession = async (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation();
    try {
      await deleteSession(sessionId);
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
    } catch (err) {
      console.error('Failed to delete session:', err);
    }
  };

  const handleModelChange = async (provider: string, modelName: string) => {
    try {
      const config = await updateModelConfig(provider, modelName);
      setModelConfig(config);
      setIsModelOpen(false);
    } catch (err) {
      console.error('Failed to update model:', err);
    }
  };

  const providerOptions = [
    { provider: 'ollama', model: 'llama3.2:3b', label: 'Ollama llama3.2:3b' },
    { provider: 'ollama', model: 'mistral', label: 'Ollama mistral' },
    { provider: 'openai', model: 'gpt-4o-mini', label: 'OpenAI gpt-4o-mini' },
    { provider: 'openai', model: 'gpt-4o', label: 'OpenAI gpt-4o' },
    { provider: 'anthropic', model: 'claude-3-5-haiku-20241022', label: 'Claude Haiku' },
    { provider: 'anthropic', model: 'claude-3-5-sonnet-20241022', label: 'Claude Sonnet' },
  ];

  return (
    <aside className="flex flex-col h-full w-60 bg-surface border-r border-border flex-shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-2.5 px-4 py-4 border-b border-border">
        <div className="w-8 h-8 rounded-xl bg-accent flex items-center justify-center shadow-accent">
          <BrainCircuitIcon className="w-4 h-4 text-white" />
        </div>
        <div>
          <div className="text-sm font-semibold text-text-primary leading-none">Lenny</div>
          <div className="text-xs text-text-muted mt-0.5">Growth Assistant</div>
        </div>
      </div>

      {/* New Chat button */}
      <div className="px-3 py-3">
        <button
          id="new-chat-btn"
          onClick={handleNewChat}
          disabled={isCreating}
          className="w-full btn-accent flex items-center gap-2 justify-center text-sm"
        >
          <PlusIcon className="w-4 h-4" />
          {isCreating ? 'Creating...' : 'New Chat'}
        </button>
      </div>

      {/* Session list */}
      <div className="flex-1 overflow-y-auto px-2 py-1">
        {sessions.length === 0 ? (
          <div className="text-center py-8">
            <MessageSquareIcon className="w-8 h-8 text-text-muted mx-auto mb-2" />
            <p className="text-xs text-text-muted">No chats yet.</p>
            <p className="text-xs text-text-muted">Click "New Chat" to begin.</p>
          </div>
        ) : (
          <div className="space-y-0.5">
            <p className="text-xs text-text-muted px-2 py-1 uppercase tracking-wider font-medium">
              Recent
            </p>
            {sessions.map((session) => (
              <div
                key={session.id}
                className={cn(
                  'session-item group relative',
                  activeSessionId === session.id && 'active',
                )}
                onClick={() => onSessionSelect(session)}
                onMouseEnter={() => setHoveredId(session.id)}
                onMouseLeave={() => setHoveredId(null)}
                role="button"
                aria-label={`Open chat: ${session.title}`}
              >
                <MessageSquareIcon className="w-3.5 h-3.5 flex-shrink-0" />
                <span className="truncate flex-1">{session.title}</span>
                {hoveredId === session.id && (
                  <button
                    onClick={(e) => handleDeleteSession(e, session.id)}
                    className="opacity-0 group-hover:opacity-100 transition-opacity p-1 rounded hover:bg-error/20 hover:text-error"
                    aria-label="Delete session"
                  >
                    <TrashIcon className="w-3 h-3" />
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Model Selector */}
      <div className="border-t border-border p-3">
        <div className="relative">
          <button
            id="model-selector-btn"
            onClick={() => setIsModelOpen(!isModelOpen)}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-xl bg-background hover:bg-surface-hover transition-colors text-left"
          >
            <div className="w-2 h-2 rounded-full bg-success flex-shrink-0" />
            <div className="flex-1 min-w-0">
              <div className="text-xs text-text-muted">Model</div>
              <div className="text-xs text-text-primary truncate font-medium">
                {modelConfig?.provider}/{modelConfig?.model_name}
              </div>
            </div>
            <ChevronDownIcon
              className={cn(
                'w-3.5 h-3.5 text-text-muted transition-transform',
                isModelOpen && 'rotate-180',
              )}
            />
          </button>

          {isModelOpen && (
            <div className="absolute bottom-full left-0 right-0 mb-1 bg-surface border border-border rounded-xl shadow-glass overflow-hidden z-50 animate-fade-in">
              {providerOptions.map((opt) => (
                <button
                  key={`${opt.provider}-${opt.model}`}
                  onClick={() => handleModelChange(opt.provider, opt.model)}
                  className={cn(
                    'w-full text-left px-3 py-2 text-xs hover:bg-surface-hover transition-colors',
                    modelConfig?.provider === opt.provider &&
                      modelConfig?.model_name === opt.model
                      ? 'text-accent font-medium'
                      : 'text-text-secondary',
                  )}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}
