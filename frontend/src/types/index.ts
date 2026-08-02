// TypeScript interfaces shared across the frontend

export interface Session {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Artifact {
  id: string;
  message_id: string;
  type: 'html' | 'markdown';
  content: string;
  created_at: string;
}

export interface Message {
  id: string;
  session_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  intent: string | null;
  created_at: string;
  artifact?: Artifact | null;
}

export interface SessionDetail extends Session {
  messages: Message[];
}

export interface ChatRequest {
  session_id: string;
  message: string;
}

export interface StreamEvent {
  token?: string;
  done?: boolean;
  intent?: string;
  message_id?: string;
  artifact?: {
    id: string;
    message_id: string;
    type: 'html' | 'markdown';
    content_length: number;
  } | null;
  error?: string;
}

export interface ModelConfig {
  provider: 'ollama' | 'openai' | 'anthropic';
  model_name: string;
  message?: string;
}

export type Intent =
  | 'question_answer'
  | 'ship30'
  | 'artifact_generation'
  | 'general_chat';
