import { styled } from "@mui/material/styles";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import Avatar from "@mui/material/Avatar";
import Box from "@mui/material/Box";
import { ChatMessage } from "../types/chat";
import ReactMarkdown from "react-markdown";
import PersonIcon from "@mui/icons-material/Person";
import SmartToyIcon from "@mui/icons-material/SmartToy";

const MessageContainer = styled(Paper)(({ theme }) => ({
  padding: theme.spacing(2),
  marginBottom: theme.spacing(1),
  maxWidth: "85%",
  wordBreak: "break-word",
  display: "flex",
  gap: theme.spacing(2),
  "& pre": {
    backgroundColor: theme.palette.grey[100],
    padding: theme.spacing(1),
    borderRadius: theme.shape.borderRadius,
    overflow: "auto",
    width: "100%",
  },
  "& code": {
    backgroundColor: theme.palette.grey[100],
    padding: "2px 4px",
    borderRadius: "4px",
    fontSize: "0.9em",
  },
}));

const UserMessage = styled(MessageContainer)({
  marginLeft: "auto",
  backgroundColor: "#e3f2fd",
});

const AssistantMessage = styled(MessageContainer)({
  marginRight: "auto",
  backgroundColor: "#f5f5f5",
});

interface ChatMessageProps {
  message: ChatMessage;
}

export const ChatMessageComponent = ({ message }: ChatMessageProps) => {
  const MessageComponent =
    message.role === "user" ? UserMessage : AssistantMessage;

  return (
    <MessageComponent elevation={1}>
      <Avatar
        sx={{
          bgcolor: message.role === "user" ? "primary.main" : "secondary.main",
          width: 40,
          height: 40,
        }}
      >
        {message.role === "user" ? <PersonIcon /> : <SmartToyIcon />}
      </Avatar>
      <Box sx={{ flex: 1 }}>
        <Typography variant="subtitle2" sx={{ mb: 1, fontWeight: "bold" }}>
          {message.role === "user" ? "You" : "Assistant"}
        </Typography>
        <Box
          sx={{
            "& > *": { mt: 1 },
            wordBreak: "break-word",
          }}
        >
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </Box>
      </Box>
    </MessageComponent>
  );
};
