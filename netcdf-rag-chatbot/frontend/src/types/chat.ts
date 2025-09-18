export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface APIResponse {
  message: string;
  visualization?: any;
  suggestions?: string[];
  source_info?: string;
}

export interface ChatResponse {
  status: string;
  data: {
    answer: string;
    sources: Array<{
      source: string;
      type: string;
    }>;
    context_snippets: string[];
    visualizations?: {
      [key: string]: {
        type: "line" | "scatter" | "bar" | "heatmap";
        title: string;
        x?: number[] | string[];
        y?: number[] | string[];
        z?: number[][];
      };
    };
  };
}
