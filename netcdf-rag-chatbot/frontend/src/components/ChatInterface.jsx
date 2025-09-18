// components/ChatInterface.js
import React, { useState, useRef, useEffect } from 'react';
import {
  Paper,
  Box,
  TextField,
  Button,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  CircularProgress,
  IconButton,
  Divider
} from '@mui/material';
import {
  Send as SendIcon,
  Clear as ClearIcon,
  Person as PersonIcon,
  Android as AndroidIcon
} from '@mui/icons-material';

const ChatInterface = ({ onSendMessage, loading, onClearSession }) => {
  const [message, setMessage] = useState('');
  const [userType, setUserType] = useState('general');
  const [chatHistory, setChatHistory] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory]);

  const handleSendMessage = async () => {
    if (!message.trim() || loading) return;

    const userMessage = message.trim();
    setMessage('');

    // Add user message to chat
    setChatHistory(prev => [...prev, {
      type: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    }]);

    try {
      const response = await onSendMessage(userMessage, userType);

      // Add assistant response to chat
      setChatHistory(prev => [...prev, {
        type: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        suggestions: response.suggestions || []
      }]);

      // Update suggestions
      setSuggestions(response.suggestions || []);

    } catch (error) {
      setChatHistory(prev => [...prev, {
        type: 'error',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      }]);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleClearChat = () => {
    setChatHistory([]);
    setSuggestions([]);
    onClearSession();
  };

  const handleSuggestionClick = (suggestion) => {
    setMessage(suggestion);
  };

  const formatMessage = (content) => {
    // Simple markdown-like formatting
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`(.*?)`/g, '<code>$1</code>')
      .replace(/\n/g, '<br />');
  };

  const quickActions = [
    { label: 'Dataset Overview', message: 'Give me a comprehensive overview of this dataset' },
    { label: 'Data Quality', message: 'Analyze the data quality and any issues' },
    { label: 'Variables', message: 'Show me all available variables with descriptions' },
    { label: 'Help', message: 'What kind of questions can I ask about this dataset?' }
  ];

  return (
    <Paper sx={{ height: '70vh', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Typography variant="h6" gutterBottom>
          NetCDF Data Assistant
        </Typography>

        <FormControl size="small" sx={{ minWidth: 150, mb: 2 }}>
          <InputLabel>User Type</InputLabel>
          <Select
            value={userType}
            label="User Type"
            onChange={(e) => setUserType(e.target.value)}
          >
            <MenuItem value="general">General</MenuItem>
            <MenuItem value="scientist">Scientist</MenuItem>
            <MenuItem value="student">Student</MenuItem>
            <MenuItem value="analyst">Analyst</MenuItem>
          </Select>
        </FormControl>

        {/* Quick Action Buttons */}
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 1 }}>
          {quickActions.map((action, index) => (
            <Chip
              key={index}
              label={action.label}
              size="small"
              onClick={() => setMessage(action.message)}
              sx={{ cursor: 'pointer' }}
            />
          ))}
        </Box>
      </Box>

      {/* Chat Messages */}
      <Box sx={{ flex: 1, overflow: 'auto', p: 1, bgcolor: '#fafafa' }}>
        {chatHistory.length === 0 ? (
          <Box sx={{ textAlign: 'center', mt: 4 }}>
            <Typography variant="body2" color="textSecondary">
              Welcome! Ask me anything about your NetCDF dataset.
            </Typography>
            <Typography variant="caption" color="textSecondary" sx={{ mt: 1, display: 'block' }}>
              Select your user type above for personalized responses
            </Typography>
          </Box>
        ) : (
          chatHistory.map((msg, index) => (
            <Box key={index} sx={{ mb: 2 }}>
              <Box
                sx={{
                  display: 'flex',
                  justifyContent: msg.type === 'user' ? 'flex-end' : 'flex-start',
                  mb: 1
                }}
              >
                <Box
                  sx={{
                    maxWidth: '80%',
                    p: 2,
                    borderRadius: 2,
                    bgcolor: msg.type === 'user'
                      ? 'primary.main'
                      : msg.type === 'error'
                        ? 'error.main'
                        : 'white',
                    color: msg.type === 'user' || msg.type === 'error' ? 'white' : 'text.primary',
                    boxShadow: 1
                  }}
                >
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    {msg.type === 'user' ? <PersonIcon sx={{ mr: 1, fontSize: 16 }} /> : <AndroidIcon sx={{ mr: 1, fontSize: 16 }} />}
                    <Typography variant="caption" sx={{ opacity: 0.8 }}>
                      {msg.type === 'user' ? 'You' : 'Assistant'}
                    </Typography>
                  </Box>
                  <Typography
                    variant="body2"
                    dangerouslySetInnerHTML={{ __html: formatMessage(msg.content) }}
                  />
                </Box>
              </Box>
            </Box>
          ))
        )}

        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 2 }}>
            <CircularProgress size={24} />
          </Box>
        )}

        <div ref={messagesEndRef} />
      </Box>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
          <Typography variant="caption" color="textSecondary" gutterBottom>
            Suggested follow-up questions:
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 1 }}>
            {suggestions.slice(0, 3).map((suggestion, index) => (
              <Chip
                key={index}
                label={suggestion}
                size="small"
                variant="outlined"
                onClick={() => handleSuggestionClick(suggestion)}
                sx={{ cursor: 'pointer', fontSize: '0.7rem' }}
              />
            ))}
          </Box>
        </Box>
      )}

      <Divider />

      {/* Input Area */}
      <Box sx={{ p: 2 }}>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-end' }}>
          <TextField
            fullWidth
            multiline
            maxRows={4}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about your data..."
            size="small"
            disabled={loading}
            sx={{ bgcolor: 'white' }}
          />
          <Button
            variant="contained"
            onClick={handleSendMessage}
            disabled={!message.trim() || loading}
            sx={{ minWidth: 'auto', p: 1.5 }}
          >
            <SendIcon />
          </Button>
          <IconButton
            onClick={handleClearChat}
            disabled={loading}
            color="secondary"
            sx={{ p: 1.5 }}
          >
            <ClearIcon />
          </IconButton>
        </Box>
      </Box>
    </Paper>
  );
};

export default ChatInterface;
