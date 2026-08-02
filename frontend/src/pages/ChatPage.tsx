import { useState, useEffect } from 'react';
import type { Session, Artifact } from '../types';
import { useChat } from '../hooks/useChat';
import { Sidebar } from '../components/Sidebar';
import { ChatPanel } from '../components/ChatPanel';
import { ArtifactViewer } from '../components/ArtifactViewer';
import { createSession } from '../services/api';

export function ChatPage() {
  const [activeSession, setActiveSession] = useState<Session | null>(null);
  const [selectedArtifact, setSelectedArtifact] = useState<Artifact | null>(null);

  const {
    messages,
    isStreaming,
    streamingContent,
    activeArtifact,
    sendMessage,
    loadSession,
    stopStreaming,
  } = useChat();

  // Initialize with a default session if none active
  useEffect(() => {
    initDefaultSession();
  }, []);

  // Update selected artifact when activeArtifact in hook changes
  useEffect(() => {
    if (activeArtifact) {
      setSelectedArtifact(activeArtifact);
    }
  }, [activeArtifact]);

  const initDefaultSession = async () => {
    try {
      const session = await createSession();
      setActiveSession(session);
      await loadSession(session.id);
    } catch (err) {
      console.error('Failed to init session:', err);
    }
  };

  const handleSelectSession = (session: Session) => {
    setActiveSession(session);
    loadSession(session.id);
    setSelectedArtifact(null);
  };

  const handleNewSession = (session: Session) => {
    setActiveSession(session);
    loadSession(session.id);
    setSelectedArtifact(null);
  };

  const handleSendMessage = (text: string) => {
    if (!activeSession) return;
    sendMessage(activeSession.id, text);
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-background">
      {/* Left Sidebar */}
      <Sidebar
        activeSessionId={activeSession?.id || null}
        onSessionSelect={handleSelectSession}
        onNewSession={handleNewSession}
      />

      {/* Main Chat Area */}
      <ChatPanel
        messages={messages}
        isStreaming={isStreaming}
        streamingContent={streamingContent}
        onSendMessage={handleSendMessage}
        onStopStreaming={stopStreaming}
        onOpenArtifact={(art) => setSelectedArtifact(art)}
      />

      {/* Right Artifact Viewer Panel */}
      {selectedArtifact && (
        <ArtifactViewer
          artifact={selectedArtifact}
          onClose={() => setSelectedArtifact(null)}
        />
      )}
    </div>
  );
}
