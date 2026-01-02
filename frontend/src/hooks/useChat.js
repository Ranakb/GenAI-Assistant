import { useState } from "react";
import { queryAgent } from "../api/queryApi";

export const useChat = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (text) => {
    setLoading(true);

    setMessages((prev) => [
      ...prev,
      { role: "user", text },
    ]);

    try {
      const data = await queryAgent(text);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          category: data.category,
          sources: data.evaluation,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Something went wrong. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return { messages, sendMessage, loading };
};
