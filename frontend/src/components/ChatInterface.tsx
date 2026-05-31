/**
 * ChatInterface component
 * Chat-based CV refinement with diff view and auto-push
 * 
 * **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.6, 6.7, 5.8, 5.9**
 */

import React, { useState, useRef, useEffect } from 'react';
import { apiClient, ChatRequest } from '../api/client';
import { useSession } from '../contexts/SessionContext';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  hasChanges?: boolean;
  newLatex?: string;
  timestamp: Date;
}

interface ChatInterfaceProps {
  provider: string;
  modelName: string;
  apiKey?: string;
  baseUrl?: string;
  onPushComplete?: (success: boolean) => void;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  provider,
  modelName,
  apiKey,
  baseUrl,
  onPushComplete,
}) => {
  const { session, setLatexCV } = useSession();
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isPushing, setIsPushing] = useState(false);
  const [pendingChanges, setPendingChanges] = useState<string | null>(null);
  const [showDiff, setShowDiff] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;
    if (!session.latexCV) {
      setError('No CV available. Please generate a CV first.');
      return;
    }

    const userMessage = inputMessage.trim();
    setInputMessage('');
    setError(null);

    // Add user message to chat
    const newUserMessage: Message = {
      role: 'user',
      content: userMessage,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, newUserMessage]);
    setIsLoading(true);

    try {
      const request: ChatRequest = {
        message: userMessage,
        provider,
        model_name: modelName,
        api_key: apiKey,
        base_url: baseUrl,
      };

      const response = await apiClient.chatRefine(request);

      if (response.error) {
        throw new Error(response.error);
      }

      // Add AI response to chat
      const aiMessage: Message = {
        role: 'assistant',
        content: response.response,
        hasChanges: response.has_changes,
        newLatex: response.new_latex,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);

      // Store pending changes if any
      if (response.has_changes && response.new_latex) {
        setPendingChanges(response.new_latex);
        setShowDiff(true);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
      // Remove the user message if request failed
      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  const handleAcceptChanges = async () => {
    if (!pendingChanges) return;

    setIsPushing(true);
    setError(null);

    try {
      // Accept changes
      await apiClient.acceptChanges(pendingChanges);

      // Update session with new CV
      if (session.cvFilename) {
        setLatexCV(pendingChanges, session.cvFilename);
      }

      // Auto-push to GitHub
      const pushResponse = await apiClient.pushToGitHub();

      if (pushResponse.success) {
        // Add system message about successful push
        const systemMessage: Message = {
          role: 'assistant',
          content: `✓ Changes accepted and pushed to GitHub successfully.\nCommit: ${pushResponse.commit_message || 'CV updated'}`,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, systemMessage]);

        // Clear pending changes
        setPendingChanges(null);
        setShowDiff(false);

        // Notify parent
        onPushComplete?.(true);
      } else {
        throw new Error(pushResponse.error || 'Push failed');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to accept changes');
      onPushComplete?.(false);
    } finally {
      setIsPushing(false);
    }
  };

  const handleRejectChanges = () => {
    setPendingChanges(null);
    setShowDiff(false);
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const renderDiffView = () => {
    if (!showDiff || !pendingChanges || !session.latexCV) return null;

    // Simple diff: show old and new side by side
    const oldLines = session.latexCV.split('\n');
    const newLines = pendingChanges.split('\n');
    const maxLines = Math.max(oldLines.length, newLines.length);

    // Check if CV might exceed 2 pages (rough heuristic: >100 lines)
    const exceedsTwoPages = newLines.length > 100;

    return (
      <div className="border border-border rounded-lg p-4 mb-4 bg-surface">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-medium text-text-primary">Proposed Changes</h3>
          <div className="flex gap-2">
            <button
              onClick={handleRejectChanges}
              disabled={isPushing}
              className="px-3 py-1 text-sm text-text-secondary hover:text-text-primary border border-border rounded hover:bg-white transition-colors disabled:opacity-50"
            >
              Reject
            </button>
            <button
              onClick={handleAcceptChanges}
              disabled={isPushing}
              className="px-3 py-1 text-sm text-white bg-google-blue hover:bg-google-blue-hover rounded transition-colors disabled:opacity-50"
            >
              {isPushing ? 'Accepting & Pushing...' : 'Accept & Push'}
            </button>
          </div>
        </div>

        {exceedsTwoPages && (
          <div className="mb-3 p-3 bg-yellow-50 border border-yellow-200 rounded text-sm text-yellow-800">
            ⚠️ Warning: The updated CV may exceed 2 pages ({newLines.length} lines). Consider condensing content.
          </div>
        )}

        <div className="grid grid-cols-2 gap-4 max-h-96 overflow-auto">
          <div>
            <div className="text-xs font-medium text-text-secondary mb-2">Current CV</div>
            <pre className="text-xs bg-white p-3 rounded border border-border overflow-x-auto">
              {session.latexCV}
            </pre>
          </div>
          <div>
            <div className="text-xs font-medium text-text-secondary mb-2">Updated CV</div>
            <pre className="text-xs bg-white p-3 rounded border border-border overflow-x-auto">
              {pendingChanges}
            </pre>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="border-b border-border pb-4 mb-4">
        <h2 className="text-xl font-semibold text-text-primary">Refine Your CV</h2>
        <p className="text-sm text-text-secondary mt-1">
          Chat with AI to iteratively improve your CV. Changes are automatically pushed to GitHub after acceptance.
        </p>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-sm text-red-800">
          {error}
        </div>
      )}

      {/* Diff View */}
      {renderDiffView()}

      {/* Auto-push Status */}
      {!showDiff && messages.length > 0 && (
        <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded text-sm text-blue-800">
          ℹ️ Auto-push enabled: Changes will be pushed to GitHub automatically after acceptance.
        </div>
      )}

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto mb-4 space-y-4 min-h-[300px] max-h-[500px]">
        {messages.length === 0 && (
          <div className="text-center text-text-secondary py-8">
            <p className="text-sm">No messages yet. Start a conversation to refine your CV.</p>
            <p className="text-xs mt-2">
              Example: "Add more details about my Python experience" or "Make the summary more concise"
            </p>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-4 py-3 ${
                message.role === 'user'
                  ? 'bg-google-blue text-white'
                  : 'bg-surface text-text-primary border border-border'
              }`}
            >
              <div className="flex items-start gap-2">
                <div className="flex-shrink-0 mt-1">
                  {message.role === 'user' ? (
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        fillRule="evenodd"
                        d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z"
                        clipRule="evenodd"
                      />
                    </svg>
                  ) : (
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M2 5a2 2 0 012-2h7a2 2 0 012 2v4a2 2 0 01-2 2H9l-3 3v-3H4a2 2 0 01-2-2V5z" />
                      <path d="M15 7v2a4 4 0 01-4 4H9.828l-1.766 1.767c.28.149.599.233.938.233h2l3 3v-3h2a2 2 0 002-2V9a2 2 0 00-2-2h-1z" />
                    </svg>
                  )}
                </div>
                <div className="flex-1">
                  <div className="text-xs font-medium mb-1 opacity-75">
                    {message.role === 'user' ? 'You' : 'AI Assistant'}
                  </div>
                  <div className="text-sm whitespace-pre-wrap break-words">
                    {message.content}
                  </div>
                  {message.hasChanges && (
                    <div className="mt-2 text-xs opacity-75">
                      📝 Proposed changes available above
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-surface text-text-primary border border-border rounded-lg px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-google-blue rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-google-blue rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-google-blue rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                <span className="text-sm text-text-secondary">AI is thinking...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Message Input */}
      <div className="border-t border-border pt-4">
        <div className="flex gap-2">
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message... (Shift+Enter for new line, Enter to send)"
            disabled={isLoading || isPushing}
            className="flex-1 px-4 py-3 border border-border rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
            rows={3}
          />
          <button
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || isLoading || isPushing}
            className="px-6 py-3 bg-google-blue text-white rounded-lg hover:bg-google-blue-hover transition-colors disabled:opacity-50 disabled:cursor-not-allowed self-end"
          >
            {isLoading ? (
              <svg className="w-5 h-5 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
            ) : (
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            )}
          </button>
        </div>
        <p className="text-xs text-text-secondary mt-2">
          Press Enter to send, Shift+Enter for new line
        </p>
      </div>
    </div>
  );
};

export default ChatInterface;
