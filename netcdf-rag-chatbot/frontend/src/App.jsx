// App.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  ThemeProvider,
  createTheme,
  CssBaseline
} from '@mui/material';
import ChatInterface from './components/ChatInterface';
import DataDashboard from './components/DataDashboard';
import VisualizationPanel from './components/VisualizationPanel';
import ConversationHistory from './components/ConversationHistory';

// Configure axios defaults
axios.defaults.baseURL = 'http://localhost:8000';

const theme = createTheme({
  palette: {
    primary: {
      main: '#667eea',
      light: '#a5b4fc',
      dark: '#4338ca',
    },
    secondary: {
      main: '#764ba2',
      light: '#b794f6',
      dark: '#553c9a',
    },
    background: {
      default: '#f8fafc',
      paper: '#ffffff',
    },
    text: {
      primary: '#1e293b',
      secondary: '#64748b',
    },
  },
  typography: {
    h4: {
      fontWeight: 600,
      color: '#1e293b',
    },
    h5: {
      fontWeight: 500,
      color: '#334155',
    },
    h6: {
      fontWeight: 500,
      color: '#475569',
    },
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          textTransform: 'none',
          fontWeight: 500,
        },
      },
    },
  },
});

function App() {
  const [sessionId, setSessionId] = useState(null);
  const [datasetInfo, setDatasetInfo] = useState(null);
  const [conversationHistory, setConversationHistory] = useState([]);
  const [currentVisualization, setCurrentVisualization] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Initialize session and load dataset overview
  useEffect(() => {
    initializeApp();
  }, []);

  const initializeApp = async () => {
    try {
      setLoading(true);

      // Get dataset overview
      const overviewResponse = await axios.get('/api/dataset-overview');
      setDatasetInfo(overviewResponse.data);

      setError(null);
    } catch (err) {
      console.error('Error initializing app:', err);
      setError('Failed to load dataset information. Please check if the API server is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleChatMessage = async (message, userType) => {
    try {
      setLoading(true);

      const response = await axios.post('/api/chat', {
        message,
        user_type: userType,
        session_id: sessionId
      });

      // Update session ID if it's new
      if (response.data.session_id && response.data.session_id !== sessionId) {
        setSessionId(response.data.session_id);
      }

      // Update conversation history
      setConversationHistory(response.data.conversation_context || []);

      // Update visualization if available
      if (response.data.visualization_data) {
        setCurrentVisualization(response.data.visualization_data);
      }

      // Update dataset info if provided
      if (response.data.dataset_info) {
        setDatasetInfo(response.data.dataset_info);
      }

      return response.data;
    } catch (err) {
      console.error('Error sending message:', err);
      throw new Error('Failed to send message. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleVisualizationRequest = async (chartType, dataType) => {
    try {
      setLoading(true);

      const response = await axios.post('/api/visualization', {
        chart_type: chartType,
        data_type: dataType,
        session_id: sessionId
      });

      setCurrentVisualization(response.data);
    } catch (err) {
      console.error('Error getting visualization:', err);
      setError('Failed to generate visualization');
    } finally {
      setLoading(false);
    }
  };

  const clearSession = async () => {
    if (sessionId) {
      try {
        await axios.delete(`/api/session/${sessionId}`);
        setConversationHistory([]);
        setCurrentVisualization(null);
        setSessionId(null);
      } catch (err) {
        console.error('Error clearing session:', err);
      }
    }
  };

  if (loading && !datasetInfo) {
    return (
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            height: '100vh',
            flexDirection: 'column',
            gap: 2
          }}
        >
          <Typography variant="h5" color="textSecondary">
            Loading NetCDF Data Explorer...
          </Typography>
        </Box>
      </ThemeProvider>
    );
  }

  if (error && !datasetInfo) {
    return (
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <Container maxWidth="md" sx={{ mt: 8 }}>
          <Paper sx={{ p: 4, textAlign: 'center' }}>
            <Typography variant="h5" color="error" gutterBottom>
              Connection Error
            </Typography>
            <Typography variant="body1" color="textSecondary" paragraph>
              {error}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Make sure the API server is running on http://localhost:8000
            </Typography>
          </Paper>
        </Container>
      </ThemeProvider>
    );
  }

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ flexGrow: 1, minHeight: '100vh', bgcolor: 'background.default' }}>
        {/* Header */}
        <Box
          sx={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            py: 4,
            mb: 3
          }}
        >
          <Container maxWidth="xl">
            <Typography variant="h4" component="h1" gutterBottom align="center">
              NetCDF Scientific Data Explorer
            </Typography>
            <Typography variant="h6" align="center" sx={{ opacity: 0.9 }}>
              AI-Powered Data Analysis and Visualization Platform
            </Typography>
          </Container>
        </Box>

        <Container maxWidth="xl">
          <Grid container spacing={3}>
            {/* Left Column - Chat and Controls */}
            <Grid item xs={12} lg={4}>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                {/* Chat Interface */}
                <ChatInterface
                  onSendMessage={handleChatMessage}
                  loading={loading}
                  onClearSession={clearSession}
                />

                {/* Conversation History */}
                <ConversationHistory
                  history={conversationHistory}
                  sessionId={sessionId}
                />
              </Box>
            </Grid>

            {/* Middle Column - Dashboard */}
            <Grid item xs={12} lg={4}>
              <DataDashboard
                datasetInfo={datasetInfo}
                onVisualizationRequest={handleVisualizationRequest}
                loading={loading}
              />
            </Grid>

            {/* Right Column - Visualizations */}
            <Grid item xs={12} lg={4}>
              <VisualizationPanel
                visualizationData={currentVisualization}
                onVisualizationRequest={handleVisualizationRequest}
                loading={loading}
              />
            </Grid>
          </Grid>
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;
