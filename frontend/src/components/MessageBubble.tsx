import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { UserIcon, SparklesIcon, FileCodeIcon, ExternalLinkIcon } from 'lucide-react';
import type { Message, Artifact } from '../types';
import { cn } from '../lib/utils';

interface MessageBubbleProps {
  message: Message;
  onOpenArtifact?: (artifact: Artifact) => void;
}

export function MessageBubble({ message, onOpenArtifact }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  const getIntentBadge = (intent: string | null) => {
    if (!intent) return null;
    const labels: Record<string, { label: string; color: string }> = {
      question_answer: { label: 'Q&A Skill', color: 'bg-blue-500/10 text-blue-400 border-blue-500/20' },
      ship30: { label: 'Ship30 Essay', color: 'bg-purple-500/10 text-purple-400 border-purple-500/20' },
      artifact_generation: { label: 'Artifact Skill', color: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' },
      general_chat: { label: 'General Chat', color: 'bg-gray-500/10 text-gray-400 border-gray-500/20' },
    };

    const info = labels[intent] || { label: intent, color: 'bg-gray-500/10 text-gray-400 border-gray-500/20' };

    return (
      <span className={cn('text-[10px] px-2 py-0.5 rounded-full border font-medium uppercase tracking-wider', info.color)}>
        {info.label}
      </span>
    );
  };

  return (
    <div className={cn('flex gap-3 px-4 py-3 message-appear', isUser ? 'flex-row-reverse' : 'flex-row')}>
      {/* Avatar */}
      <div
        className={cn(
          'w-7 h-7 rounded-xl flex items-center justify-center flex-shrink-0 text-xs font-semibold shadow-sm',
          isUser ? 'bg-accent text-white' : 'bg-surface border border-border text-accent'
        )}
      >
        {isUser ? <UserIcon className="w-4 h-4" /> : <SparklesIcon className="w-4 h-4" />}
      </div>

      {/* Content Container */}
      <div className={cn('flex flex-col max-w-[85%]', isUser ? 'items-end' : 'items-start')}>
        {/* Header / Intent Badge */}
        {!isUser && message.intent && (
          <div className="mb-1 flex items-center gap-2">
            {getIntentBadge(message.intent)}
          </div>
        )}

        {/* Message Bubble */}
        <div
          className={cn(
            'rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-card',
            isUser
              ? 'bg-accent text-white rounded-tr-none'
              : 'bg-surface border border-border text-text-primary rounded-tl-none'
          )}
        >
          {isUser ? (
            <p className="whitespace-pre-wrap">{message.content}</p>
          ) : (
            <div className="prose prose-invert prose-dark max-w-none text-sm leading-relaxed">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          )}
        </div>

        {/* Artifact attachment card */}
        {message.artifact && onOpenArtifact && (
          <button
            onClick={() => onOpenArtifact(message.artifact!)}
            className="mt-2 flex items-center gap-2.5 px-3 py-2 bg-surface hover:bg-surface-hover border border-accent/30 hover:border-accent rounded-xl text-xs text-text-primary transition-all shadow-accent/10"
          >
            <FileCodeIcon className="w-4 h-4 text-accent" />
            <div className="flex flex-col text-left">
              <span className="font-medium text-text-primary">
                {message.artifact.type === 'html' ? 'HTML Artifact Generated' : 'Markdown Artifact Generated'}
              </span>
              <span className="text-[10px] text-text-muted">Click to open live viewer</span>
            </div>
            <ExternalLinkIcon className="w-3.5 h-3.5 text-accent ml-auto" />
          </button>
        )}
      </div>
    </div>
  );
}
