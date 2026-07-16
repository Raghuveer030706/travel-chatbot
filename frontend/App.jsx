"""
Travel Chatbot React Frontend
Interactive UI for the travel planning chatbot
"""

import React, { useState, useRef, useEffect } from 'react';

export default function TravelChatbot() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: '👋 Welcome to the Travel Itinerary Planner! I specialize in creating personalized travel itineraries for destinations across the United States. Tell me about your dream trip - where would you like to go, how many days do you have, and what\'s your budget?'
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionInfo, setSessionInfo] = useState(null);
  const [userId] = useState(`user-${Date.now()}`);
  const [apiEndpoint] = useState('https://y7zzkmd8i8.execute-api.us-east-1.amazonaws.com/dev');
  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputValue.trim()) return;

    // Add user message to chat
    const userMessage = inputValue;
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setInputValue('');
    setLoading(true);

    try {
      // Call the Lambda API
      const response = await fetch(apiEndpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          query: userMessage,
          user_id: userId,
          use_context: true
        })
      });

      const data = await response.json();

      if (data.statusCode === 200) {
        const body = typeof data.body === 'string' ? JSON.parse(data.body) : data.body;
        
        // Add assistant response
        setMessages(prev => [...prev, { 
          role: 'assistant', 
          content: body.response 
        }]);

        // Update session info
        if (body.metadata) {
          setSessionInfo({
            previousSessions: body.metadata.previous_sessions,
            learnedPreferences: body.metadata.learned_preferences,
            sessionSaved: body.session_saved
          });
        }
      } else {
        const body = typeof data.body === 'string' ? JSON.parse(data.body) : data.body;
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `❌ Error: ${body.error || 'Failed to get response'}`
        }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `❌ Error connecting to API: ${error.message}`
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <h1 style={styles.title}>🗺️ Travel Itinerary Planner</h1>
        <p style={styles.subtitle}>AI-powered personalized US travel planning</p>
      </div>

      {/* Session Info */}
      {sessionInfo && (
        <div style={styles.sessionInfo}>
          <div style={styles.infoItem}>
            📊 Sessions: {sessionInfo.previousSessions}
          </div>
          {sessionInfo.learnedPreferences && Object.keys(sessionInfo.learnedPreferences).length > 0 && (
            <div style={styles.infoItem}>
              🎯 Preferences learned from your trips
            </div>
          )}
          {sessionInfo.sessionSaved && (
            <div style={styles.infoItem}>
              💾 Session saved to memory
            </div>
          )}
        </div>
      )}

      {/* Chat Messages */}
      <div style={styles.messagesContainer}>
        {messages.map((msg, idx) => (
          <div
            key={idx}
            style={{
              ...styles.messageWrapper,
              justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start'
            }}
          >
            <div
              style={{
                ...styles.message,
                backgroundColor: msg.role === 'user' ? '#007AFF' : '#E9ECEF',
                color: msg.role === 'user' ? 'white' : '#000'
              }}
            >
              {msg.content}
            </div>
          </div>
        ))}
        {loading && (
          <div style={styles.messageWrapper}>
            <div style={styles.message}>
              ⏳ Generating itinerary...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div style={styles.inputContainer}>
        <textarea
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask about a trip to any US destination... (e.g., 'Plan a 5-day trip to Hawaii with $2000 budget')"
          style={styles.input}
          disabled={loading}
          rows={3}
        />
        <button
          onClick={sendMessage}
          disabled={loading || !inputValue.trim()}
          style={{
            ...styles.button,
            opacity: loading || !inputValue.trim() ? 0.5 : 1,
            cursor: loading || !inputValue.trim() ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? '⏳ Generating...' : '📤 Send'}
        </button>
      </div>

      {/* Footer */}
      <div style={styles.footer}>
        <p>🛡️ Guardrails: Only US travel • No politics/illegal • Safe & secure</p>
        <p>💾 Sessions: Last 3 sessions remembered • Your preferences learned</p>
      </div>
    </div>
  );
}

const styles = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    height: '100vh',
    backgroundColor: '#F5F5F5',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto'
  },
  header: {
    backgroundColor: '#007AFF',
    color: 'white',
    padding: '20px',
    textAlign: 'center'
  },
  title: {
    margin: '0 0 10px 0',
    fontSize: '28px'
  },
  subtitle: {
    margin: '0',
    fontSize: '14px',
    opacity: 0.9
  },
  sessionInfo: {
    display: 'flex',
    gap: '15px',
    padding: '12px 20px',
    backgroundColor: '#E7F3FF',
    borderBottom: '1px solid #B3D9FF',
    fontSize: '13px',
    flexWrap: 'wrap'
  },
  infoItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '5px'
  },
  messagesContainer: {
    flex: 1,
    overflowY: 'auto',
    padding: '20px',
    display: 'flex',
    flexDirection: 'column',
    gap: '10px'
  },
  messageWrapper: {
    display: 'flex',
    marginBottom: '10px'
  },
  message: {
    maxWidth: '80%',
    padding: '12px 16px',
    borderRadius: '12px',
    wordWrap: 'break-word',
    lineHeight: '1.4'
  },
  inputContainer: {
    padding: '20px',
    backgroundColor: 'white',
    borderTop: '1px solid #ddd',
    display: 'flex',
    gap: '10px'
  },
  input: {
    flex: 1,
    padding: '12px',
    border: '1px solid #ddd',
    borderRadius: '8px',
    fontSize: '14px',
    fontFamily: 'inherit',
    resize: 'none'
  },
  button: {
    padding: '12px 24px',
    backgroundColor: '#007AFF',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: '600',
    cursor: 'pointer'
  },
  footer: {
    padding: '12px 20px',
    backgroundColor: '#F0F0F0',
    borderTop: '1px solid #ddd',
    fontSize: '12px',
    color: '#666'
  }
};