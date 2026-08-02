import { useState, useRef, useEffect } from 'react';
import { SendIcon, StopCircleIcon, SparklesIcon, FileTextIcon, CodeIcon, HelpCircleIcon } from 'lucide-react';
import type { Message, Artifact } from '../types';
import { MessageBubble } from './MessageBubble';

interface ChatPanelProps {
  messages: Message[];
  isStreaming: boolean;
  streamingContent: string;
  onSendMessage: (text: string) => void;
  onStopStreaming: () => void;
  onOpenArtifact: (artifact: Artifact) => void;
}

export function ChatPanel({
  messages,
  isStreaming,
  streamingContent,
  onSendMessage,
  onStopStreaming,
  onOpenArtifact,
}: ChatPanelProps) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingContent]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isStreaming) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const samplePrompts = [
    {
      icon: <HelpCircleIcon className="w-4 h-4 text-blue-400" />,
      label: 'Lenny Q&A',
      prompt: 'What does Lenny say about finding product-market fit?',
    },
    {
      icon: <FileTextIcon className="w-4 h-4 text-purple-400" />,
      label: 'Ship30 Essay',
      prompt: 'Write a Ship30for30 essay about how to run effective 1-on-1s with engineers.',
    },
    {
      icon: <CodeIcon className="w-4 h-4 text-emerald-400" />,
      label: 'HTML Artifact',
      prompt: 'Generate an HTML landing page for a Product Strategy Framework.',
    },
  ];

  return (
    <div className="flex flex-col h-full flex-1 bg-background relative overflow-hidden">
      {/* Messages Scroll Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center max-w-lg mx-auto py-12">
            <div className="w-12 h-12 rounded-2xl bg-accent/10 border border-accent/20 flex items-center justify-center mb-4">
              <SparklesIcon className="w-6 h-6 text-accent" />
            </div>
            <h2 className="text-lg font-semibold text-text-primary mb-1">
              Lenny Growth Assistant
            </h2>
            <p className="text-xs text-text-muted mb-8 leading-relaxed">
              Ask questions grounded in Lenny Rachitsky's podcast transcripts, generate Ship30for30 essays, or request rich HTML/Markdown artifacts.
            </p>

            {/* Quick Prompt Starters */}
            <div className="grid grid-cols-1 gap-2.5 w-full">
              {samplePrompts.map((sample, idx) => (
                <button
                  key={idx}
                  onClick={() => onSendMessage(sample.prompt)}
                  className="flex items-center gap-3 p-3 rounded-xl bg-surface hover:bg-surface-hover border border-border text-left transition-all hover:border-accent/40 group shadow-card"
                >
                  <div className="p-2 rounded-lg bg-background group-hover:scale-105 transition-transform">
                    {sample.icon}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="text-xs font-medium text-text-primary">{sample.label}</div>
                    <div className="text-[11px] text-text-muted truncate">{sample.prompt}</div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} onOpenArtifact={onOpenArtifact} />
            ))}

            {/* Streaming assistant message bubble */}
            {isStreaming && (
              <MessageBubble
                message={{
                  id: 'streaming-temp',
                  session_id: '',
                  role: 'assistant',
                  content: streamingContent || 'Thinking...',
                  intent: null,
                  created_at: new Date().toISOString(),
                }}
              />
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form Bar */}
      <div className="p-4 border-t border-border bg-surface/50 backdrop-blur-md">
        <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative flex items-center">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask Lenny anything, generate an essay, or request an HTML artifact..."
            rows={1}
            className="w-full bg-surface border border-border focus:border-accent rounded-2xl py-3 pl-4 pr-12 text-sm text-text-primary placeholder:text-text-muted resize-none focus:outline-none focus:ring-1 focus:ring-accent shadow-card"
          />

          <div className="absolute right-2 flex items-center">
            {isStreaming ? (
              <button
                type="button"
                onClick={onStopStreaming}
                className="p-2 rounded-xl text-error hover:bg-error/10 transition-colors"
                title="Stop generating"
              >
                <StopCircleIcon className="w-5 h-5" />
              </button>
            ) : (
              <button
                type="submit"
                disabled={!input.trim()}
                className="p-2 rounded-xl text-accent hover:bg-accent/10 disabled:opacity-30 disabled:hover:bg-transparent transition-colors"
                title="Send message"
              >
                <SendIcon className="w-5 h-5" />
              </button>
            )}
          </div>
        </form>
      </div>
    </div>
  );
}
