import axios from "axios";
import { ChatResponse, APIResponse } from "../types/chat";

const API_BASE_URL = "http://localhost:8000";

export const chatApi = {
  async sendMessage(message: string): Promise<ChatResponse> {
    const response = await axios.post<APIResponse>(
      `${API_BASE_URL}/api/chat`,
      {
        message,
        history: [], // Add empty history for now
        user_type: "general"
      }
    );
    
    // Transform the response to match ChatResponse interface
    return {
      status: 'success',
      data: {
        answer: response.data.message,
        sources: [],
        context_snippets: [],
        visualizations: response.data.visualization
      }
    };
  },
};
