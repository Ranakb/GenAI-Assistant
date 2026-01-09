import { useStreamingChat } from "../hooks/useStreamingChat";
import ChatWindow from "../components/ChatWindow";
import ChatInput from "../components/ChatInput";
import FileUpload from "../components/FileUpload";


export default function ChatPage() {
  const { messages, sendMessage, loading, stopStreaming } = useStreamingChat();

  return (
    <div className="chat-page">
      <h2>GenAI Enterprise Assistant</h2>
       <FileUpload onUploadComplete={() => {
        console.log("Knowledge updated");
      }}/> 

      <ChatWindow messages={messages} />
      <ChatInput onSend={sendMessage} loading={loading} onStop={stopStreaming} />
    </div>
  );
}
