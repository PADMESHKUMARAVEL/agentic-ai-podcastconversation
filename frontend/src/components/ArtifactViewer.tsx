import { useState } from 'react';
import { XIcon, EyeIcon, CodeIcon, CopyIcon, CheckIcon, DownloadIcon } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Artifact } from '../types';
import { cn } from '../lib/utils';

interface ArtifactViewerProps {
  artifact: Artifact | null;
  onClose: () => void;
}

export function ArtifactViewer({ artifact, onClose }: ArtifactViewerProps) {
  const [activeTab, setActiveTab] = useState<'preview' | 'source'>('preview');
  const [copied, setCopied] = useState(false);

  if (!artifact) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(artifact.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const ext = artifact.type === 'html' ? 'html' : 'md';
    const blob = new Blob([artifact.content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `artifact-${artifact.id.slice(0, 8)}.${ext}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col h-full w-[450px] lg:w-[550px] bg-surface border-l border-border animate-slide-in-right flex-shrink-0">
      {/* Header Bar */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-surface-hover/50">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-accent px-2 py-0.5 rounded bg-accent/10 border border-accent/20">
            {artifact.type.toUpperCase()}
          </span>
          <span className="text-sm font-medium text-text-primary truncate max-w-[200px]">
            Artifact Preview
          </span>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-1.5">
          {/* Tab Switcher */}
          <div className="flex bg-background p-0.5 rounded-lg border border-border">
            <button
              onClick={() => setActiveTab('preview')}
              className={cn(
                'flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition-colors',
                activeTab === 'preview'
                  ? 'bg-surface text-text-primary shadow-sm'
                  : 'text-text-muted hover:text-text-primary'
              )}
            >
              <EyeIcon className="w-3.5 h-3.5" />
              Preview
            </button>
            <button
              onClick={() => setActiveTab('source')}
              className={cn(
                'flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition-colors',
                activeTab === 'source'
                  ? 'bg-surface text-text-primary shadow-sm'
                  : 'text-text-muted hover:text-text-primary'
              )}
            >
              <CodeIcon className="w-3.5 h-3.5" />
              Code
            </button>
          </div>

          <button
            onClick={handleCopy}
            className="p-1.5 rounded-lg hover:bg-background text-text-secondary hover:text-text-primary transition-colors"
            title="Copy content"
          >
            {copied ? <CheckIcon className="w-4 h-4 text-success" /> : <CopyIcon className="w-4 h-4" />}
          </button>

          <button
            onClick={handleDownload}
            className="p-1.5 rounded-lg hover:bg-background text-text-secondary hover:text-text-primary transition-colors"
            title="Download file"
          >
            <DownloadIcon className="w-4 h-4" />
          </button>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg hover:bg-background text-text-secondary hover:text-text-primary transition-colors"
            title="Close viewer"
          >
            <XIcon className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 overflow-hidden relative bg-background">
        {activeTab === 'preview' ? (
          artifact.type === 'html' ? (
            <iframe
              title="Artifact Preview"
              srcDoc={artifact.content}
              sandbox="allow-scripts"
              className="w-full h-full border-none bg-white"
            />
          ) : (
            <div className="h-full overflow-y-auto p-6 prose prose-invert prose-dark max-w-none">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {artifact.content}
              </ReactMarkdown>
            </div>
          )
        ) : (
          <pre className="h-full overflow-auto p-4 text-xs font-mono text-text-primary bg-background leading-relaxed">
            <code>{artifact.content}</code>
          </pre>
        )}
      </div>
    </div>
  );
}
