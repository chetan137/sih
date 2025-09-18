// components/ConversationHistory.js
import React, { useState } from "react";
import {
  Paper,
  Box,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  IconButton,
  Divider,
  Badge,
} from "@mui/material";
import {
  ExpandMore as ExpandMoreIcon,
  History as HistoryIcon,
  Chat as ChatIcon,
  Person as PersonIcon,
  Android as AndroidIcon,
  Schedule as ScheduleIcon,
  Clear as ClearIcon,
} from "@mui/icons-material";

const ConversationHistory = ({ history, sessionId }) => {
  const [expanded, setExpanded] = useState(false);

  const handleExpandChange = (panel) => (event, isExpanded) => {
    setExpanded(isExpanded ? panel : false);
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      hour12: true,
    });
  };

  const getTopicChips = (content) => {
    const topics = [];
    const text = content.toLowerCase();

    const topicKeywords = [
      { keyword: "temperature", label: "Temperature", color: "error" },
      { keyword: "salinity", label: "Salinity", color: "info" },
      { keyword: "pressure", label: "Pressure", color: "warning" },
      { keyword: "quality", label: "Quality", color: "success" },
      { keyword: "variable", label: "Variables", color: "primary" },
      { keyword: "dimension", label: "Dimensions", color: "secondary" },
      { keyword: "file", label: "Files", color: "default" },
      { keyword: "missing", label: "Missing Data", color: "error" },
    ];

    topicKeywords.forEach((topic) => {
      if (text.includes(topic.keyword)) {
        topics.push(topic);
      }
    });

    return topics.slice(0, 3); // Limit to 3 topics
  };

  const truncateText = (text, maxLength = 100) => {
    if (text.length <= maxLength) return text;
    return text.substr(0, maxLength) + "...";
  };

  if (!history || history.length === 0) {
    return (
      <Paper sx={{ p: 3 }}>
        <Box sx={{ textAlign: "center" }}>
          <HistoryIcon sx={{ fontSize: 48, color: "grey.400", mb: 2 }} />
          <Typography variant="h6" color="textSecondary">
            No Conversation History
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Start chatting to see your conversation history here
          </Typography>
        </Box>
      </Paper>
    );
  }

  return (
    <Paper>
      {/* Header */}
      <Box
        sx={{
          p: 2,
          borderBottom: 1,
          borderColor: "divider",
          bgcolor: "success.light",
          color: "success.contrastText",
        }}
      >
        <Box
          sx={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <Box sx={{ display: "flex", alignItems: "center" }}>
            <HistoryIcon sx={{ mr: 1 }} />
            <Typography variant="h6">Conversation History</Typography>
          </Box>
          <Badge badgeContent={history.length} color="secondary">
            <ChatIcon />
          </Badge>
        </Box>
        {sessionId && (
          <Typography variant="caption" sx={{ opacity: 0.8 }}>
            Session: {sessionId.substr(0, 8)}...
          </Typography>
        )}
      </Box>

      {/* History List */}
      <Box sx={{ maxHeight: "300px", overflow: "auto" }}>
        <List dense>
          {history
            .slice()
            .reverse()
            .map((item, index) => (
              <React.Fragment key={`${item.timestamp}-${index}`}>
                <Accordion
                  expanded={expanded === `panel-${index}`}
                  onChange={handleExpandChange(`panel-${index}`)}
                  elevation={0}
                  sx={{ "&:before": { display: "none" } }}
                >
                  <AccordionSummary
                    expandIcon={<ExpandMoreIcon />}
                    sx={{
                      minHeight: 48,
                      "&.Mui-expanded": { minHeight: 48 },
                      bgcolor: "grey.50",
                    }}
                  >
                    <Box
                      sx={{ display: "flex", alignItems: "center", flex: 1 }}
                    >
                      <Box
                        sx={{ display: "flex", alignItems: "center", mr: 2 }}
                      >
                        <PersonIcon
                          sx={{ fontSize: 16, mr: 0.5, color: "primary.main" }}
                        />
                        <Typography variant="caption" color="textSecondary">
                          {formatTimestamp(item.timestamp)}
                        </Typography>
                      </Box>
                      <Typography variant="body2" sx={{ flex: 1 }}>
                        {truncateText(item.question, 60)}
                      </Typography>
                    </Box>
                  </AccordionSummary>

                  <AccordionDetails sx={{ pt: 1 }}>
                    {/* Question */}
                    <Box sx={{ mb: 2 }}>
                      <Box
                        sx={{ display: "flex", alignItems: "center", mb: 1 }}
                      >
                        <PersonIcon
                          sx={{ fontSize: 16, mr: 1, color: "primary.main" }}
                        />
                        <Typography variant="subtitle2" color="primary">
                          Question:
                        </Typography>
                        {item.user_type && (
                          <Chip
                            label={item.user_type}
                            size="small"
                            sx={{ ml: 1, fontSize: "0.7rem" }}
                          />
                        )}
                      </Box>
                      <Typography
                        variant="body2"
                        sx={{ pl: 2.5, fontStyle: "italic" }}
                      >
                        {item.question}
                      </Typography>
                    </Box>

                    {/* Response */}
                    <Box sx={{ mb: 2 }}>
                      <Box
                        sx={{ display: "flex", alignItems: "center", mb: 1 }}
                      >
                        <AndroidIcon
                          sx={{ fontSize: 16, mr: 1, color: "secondary.main" }}
                        />
                        <Typography variant="subtitle2" color="secondary">
                          Response:
                        </Typography>
                      </Box>
                      <Typography
                        variant="body2"
                        sx={{
                          pl: 2.5,
                          bgcolor: "grey.50",
                          p: 1,
                          borderRadius: 1,
                          fontSize: "0.85rem",
                          lineHeight: 1.4,
                        }}
                      >
                        {truncateText(item.response, 200)}
                      </Typography>
                    </Box>

                    {/* Topics */}
                    <Box sx={{ mb: 1 }}>
                      <Typography
                        variant="caption"
                        color="textSecondary"
                        sx={{ mb: 0.5, display: "block" }}
                      >
                        Topics:
                      </Typography>
                      <Box
                        sx={{
                          display: "flex",
                          flexWrap: "wrap",
                          gap: 0.5,
                          pl: 2.5,
                        }}
                      >
                        {getTopicChips(item.question + " " + item.response).map(
                          (topic, topicIndex) => (
                            <Chip
                              key={topicIndex}
                              label={topic.label}
                              size="small"
                              color={topic.color}
                              sx={{ fontSize: "0.7rem", height: 20 }}
                            />
                          )
                        )}
                        {getTopicChips(item.question + " " + item.response)
                          .length === 0 && (
                          <Chip
                            label="General"
                            size="small"
                            sx={{ fontSize: "0.7rem", height: 20 }}
                          />
                        )}
                      </Box>
                    </Box>

                    {/* Timestamp */}
                    <Box
                      sx={{
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                        mt: 1,
                      }}
                    >
                      <Box sx={{ display: "flex", alignItems: "center" }}>
                        <ScheduleIcon
                          sx={{ fontSize: 12, mr: 0.5, color: "textSecondary" }}
                        />
                        <Typography variant="caption" color="textSecondary">
                          {new Date(item.timestamp).toLocaleString()}
                        </Typography>
                      </Box>
                    </Box>
                  </AccordionDetails>
                </Accordion>

                {index < history.length - 1 && <Divider />}
              </React.Fragment>
            ))}
        </List>
      </Box>

      {/* Footer Stats */}
      <Box
        sx={{ p: 2, borderTop: 1, borderColor: "divider", bgcolor: "grey.50" }}
      >
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Typography variant="caption" color="textSecondary">
            {history.length} conversation{history.length !== 1 ? "s" : ""}
          </Typography>
          <Box sx={{ display: "flex", gap: 1 }}>
            {history.length > 0 && (
              <Typography variant="caption" color="textSecondary">
                Latest:{" "}
                {formatTimestamp(history[history.length - 1]?.timestamp)}
              </Typography>
            )}
          </Box>
        </Box>

        {/* Summary of conversation topics */}
        <Box sx={{ mt: 1 }}>
          <Typography
            variant="caption"
            color="textSecondary"
            sx={{ mb: 0.5, display: "block" }}
          >
            Session Topics:
          </Typography>
          <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5 }}>
            {(() => {
              const allTopics = history.flatMap((item) =>
                getTopicChips(item.question + " " + item.response)
              );
              const uniqueTopics = allTopics.filter(
                (topic, index, self) =>
                  self.findIndex((t) => t.label === topic.label) === index
              );
              return uniqueTopics
                .slice(0, 4)
                .map((topic, index) => (
                  <Chip
                    key={index}
                    label={topic.label}
                    size="small"
                    color={topic.color}
                    sx={{ fontSize: "0.65rem", height: 18 }}
                  />
                ));
            })()}
          </Box>
        </Box>
      </Box>
    </Paper>
  );
};

export default ConversationHistory;
