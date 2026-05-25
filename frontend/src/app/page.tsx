"use client";

import { useState, useEffect, useRef } from "react";
import "./globals.css";

type Document = {
  id: string;
  filename: string;
  status: string;
  created_at: string;
};

type Citation = {
  filename: string;
  page: number;
};

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
};

export default function Dashboard() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [threadId, setThreadId] = useState<string | null>(null);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const API_BASE = "http://localhost:8000/api/v1";

  // Dummy user simulation
  const dummyHeaders = {
    "dummy-user-id": "test-user-1"
  };

  useEffect(() => {
    fetchDocuments();
    // Poll for document status updates every 5 seconds if any doc is pending
    const intervalId = setInterval(() => {
      setDocuments(currentDocs => {
        if (currentDocs.some(d => d.status === 'pending')) {
          fetchDocuments();
        }
        return currentDocs;
      });
    }, 5000);
    return () => clearInterval(intervalId);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const fetchDocuments = async () => {
    try {
      const res = await fetch(`${API_BASE}/documents`, { headers: dummyHeaders });
      if (!res.ok) return;
      const data = await res.json();
      setDocuments(data);
    } catch (e) {
      console.error("Failed to fetch documents", e);
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      await fetch(`${API_BASE}/documents/`, {
        method: "POST",
        headers: dummyHeaders,
        body: formData,
      });
      await fetchDocuments();
    } catch (e) {
      console.error(e);
      alert("Failed to upload document");
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMsg: Message = { id: Date.now().toString(), role: "user", content: inputValue };
    setMessages(prev => [...prev, userMsg]);
    setInputValue("");
    setIsTyping(true);

    try {
      const res = await fetch(`${API_BASE}/chat/`, {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          ...dummyHeaders
        },
        body: JSON.stringify({
          thread_id: threadId,
          message: userMsg.content
        })
      });
      
      const data = await res.json();
      setThreadId(data.thread_id);
      
      // Group unique citations
      const uniqueCitations = data.citations?.filter((v: Citation, i: number, a: Citation[]) => 
        a.findIndex(t => (t.filename === v.filename && t.page === v.page)) === i
      );

      setMessages(prev => [...prev, {
        id: data.message_id,
        role: "assistant",
        content: data.reply,
        citations: uniqueCitations
      }]);
    } catch (e) {
      console.error(e);
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        role: "assistant",
        content: "Sorry, I encountered an error connecting to the AI backend. Please make sure the backend is running."
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="dashboard">
      <div className="sidebar">
        <h2>Knowledge Base</h2>
        
        <div className="upload-section">
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            accept=".pdf" 
            style={{ display: "none" }} 
          />
          <button className="upload-btn" onClick={handleUploadClick} disabled={isUploading}>
            {isUploading ? (
              <span>Uploading...</span>
            ) : (
              <>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                  <polyline points="17 8 12 3 7 8"></polyline>
                  <line x1="12" y1="3" x2="12" y2="15"></line>
                </svg>
                Upload PDF
              </>
            )}
          </button>
        </div>

        <div className="doc-list">
          {documents.map((doc) => (
            <div key={doc.id} className="doc-item">
              <div className="doc-header">
                <span className="doc-name" title={doc.filename}>{doc.filename}</span>
              </div>
              <span className={`doc-status ${doc.status}`}>{doc.status}</span>
            </div>
          ))}
          {documents.length === 0 && !isUploading && (
            <div style={{ color: "var(--text-secondary)", fontSize: "0.9rem", textAlign: "center", marginTop: "20px" }}>
              No documents yet.
            </div>
          )}
        </div>
      </div>

      <div className="chat-area">
        <div className="chat-messages">
          {messages.length === 0 ? (
            <div style={{ margin: "auto", textAlign: "center", color: "var(--text-secondary)" }}>
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" style={{ marginBottom: "20px", opacity: 0.5, margin: "0 auto" }}>
                <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path>
              </svg>
              <h2>How can I help you today?</h2>
              <p style={{ marginTop: "10px" }}>Upload a document to start chatting with your data.</p>
            </div>
          ) : (
            messages.map((msg) => (
              <div key={msg.id} className={`message ${msg.role}`}>
                <div className="bubble">
                  {msg.content}
                </div>
                {msg.citations && msg.citations.length > 0 && (
                  <div className="citations">
                    {msg.citations.map((cite, idx) => (
                      <span key={idx} className="citation-tag">
                        {cite.filename} (p. {cite.page})
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
          
          {isTyping && (
            <div className="message assistant">
              <div className="bubble" style={{ display: "flex", gap: "6px", padding: "16px 24px" }}>
                <div style={{ width: "8px", height: "8px", backgroundColor: "var(--text-secondary)", borderRadius: "50%", animation: "bounce 1.4s infinite ease-in-out both" }}></div>
                <div style={{ width: "8px", height: "8px", backgroundColor: "var(--text-secondary)", borderRadius: "50%", animation: "bounce 1.4s infinite ease-in-out both", animationDelay: "0.2s" }}></div>
                <div style={{ width: "8px", height: "8px", backgroundColor: "var(--text-secondary)", borderRadius: "50%", animation: "bounce 1.4s infinite ease-in-out both", animationDelay: "0.4s" }}></div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        <div className="input-area">
          <div className="input-container">
            <input 
              type="text" 
              className="chat-input" 
              placeholder="Ask a question about your documents..." 
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
            />
            <button className="send-btn" onClick={handleSendMessage} disabled={!inputValue.trim() || isTyping}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
