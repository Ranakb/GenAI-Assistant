import { useState, useCallback, useRef } from "react";

/**
 * Hook for streaming chat via WebSocket.
 * Sends queries and receives tokens in real-time (ChatGPT-style typing).
 */
export const useStreamingChat = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const wsRef = useRef(null);
  const messageBufferRef = useRef("");

  const sendMessage = useCallback(async (text) => {
    if (!text.trim()) return;

    setLoading(true);
    messageBufferRef.current = "";

    // Add user message
    setMessages((prev) => [
      ...prev,
      { role: "user", text, id: Date.now() },
    ]);

    try {
      // Create WebSocket connection
      const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
      // Connect to backend server on port 8000 instead of frontend dev server
      const wsUrl = `${protocol}//localhost:8000/ws/query`;
      
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      let metadata = { category: "", sources: [] };
      let confidenceScore = 0;
      let evidence = [];
      let assistantMessageId = Date.now() + 1;

      ws.onopen = () => {
        console.log("✅ WebSocket connected to", wsUrl);
        // Send query
        ws.send(JSON.stringify({ question: text }));
      };

      ws.onmessage = (event) => {
        const message = JSON.parse(event.data);

        if (message.type === "metadata") {
          metadata = message.data;
          // Add placeholder assistant message
          setMessages((prev) => [
            ...prev,
            {
              id: assistantMessageId,
              role: "assistant",
              text: "",
              category: metadata.category,
              sources: metadata.sources,
              confidence: 0,
              evidence: [],
              isStreaming: true,
            },
          ]);
        } else if (message.type === "token") {
          messageBufferRef.current += message.data;
          // Update the assistant message with accumulated text
          setMessages((prev) => {
            const updated = [...prev];
            const lastIdx = updated.length - 1;
            if (updated[lastIdx]?.id === assistantMessageId) {
              updated[lastIdx] = {
                ...updated[lastIdx],
                text: messageBufferRef.current,
              };
            }
            return updated;
          });
        } else if (message.type === "confidence") {
          confidenceScore = message.data.score;
          // Update confidence score in message
          setMessages((prev) => {
            const updated = [...prev];
            const lastIdx = updated.length - 1;
            if (updated[lastIdx]?.id === assistantMessageId) {
              updated[lastIdx] = {
                ...updated[lastIdx],
                confidence: confidenceScore,
              };
            }
            return updated;
          });
        } else if (message.type === "evidence") {
          evidence = message.data;
          // Update evidence in message
          setMessages((prev) => {
            const updated = [...prev];
            const lastIdx = updated.length - 1;
            if (updated[lastIdx]?.id === assistantMessageId) {
              updated[lastIdx] = {
                ...updated[lastIdx],
                evidence: evidence,
              };
            }
            return updated;
          });
        } else if (message.type === "done") {
          // Mark streaming complete
          setMessages((prev) => {
            const updated = [...prev];
            const lastIdx = updated.length - 1;
            if (updated[lastIdx]?.id === assistantMessageId) {
              updated[lastIdx] = {
                ...updated[lastIdx],
                isStreaming: false,
              };
            }
            return updated;
          });
          setLoading(false);
        } else if (message.type === "error") {
          setMessages((prev) => [
            ...prev,
            {
              role: "assistant",
              text: `Error: ${message.data}`,
              isError: true,
            },
          ]);
          setLoading(false);
        }
      };

      ws.onerror = (error) => {
        console.error("❌ WebSocket error:", error);
        console.error("Failed URL:", wsUrl);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            text: "Connection error. Make sure the backend server is running on http://localhost:8000",
            isError: true,
          },
        ]);
        setLoading(false);
      };

      ws.onclose = () => {
        setLoading(false);
      };
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Something went wrong. Please try again.",
          isError: true,
        },
      ]);
      setLoading(false);
    }
  }, []);

  const stopStreaming = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close();
      setLoading(false);
    }
  }, []);

  return { messages, sendMessage, loading, stopStreaming };
};
