"use client";

import { useState } from 'react';

interface ChatMessage {
  type: 'user' | 'bot';
  text: string;
}

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<'initial' | 'uploading' | 'ready' | 'error'>('initial');
  const [query, setQuery] = useState<string>('');
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [loadingResponse, setLoadingResponse] = useState<boolean>(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleFileUpload = async () => {
    if (!file) {
      alert('Please select a PDF file first.');
      return;
    }

    setStatus('uploading');
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://127.0.0.1:5000/upload-pdf', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        setStatus('ready');
        alert('Document processed and ready for queries!');
      } else {
        const errorData = await response.json();
        setStatus('error');
        alert(`Error: ${errorData.message}`);
      }
    } catch (error) {
      setStatus('error');
      console.error('Upload failed:', error);
      alert('Failed to connect to the backend server.');
    }
  };

  const handleQuerySubmit = async (e: React.FormEvent<HTMLFormElement>) => {
  e.preventDefault();
  if (!query.trim()) return;

  const newChatHistory: ChatMessage[] = [...chatHistory, { type: 'user', text: query }];
  setChatHistory(newChatHistory); // The type here is now correct
  setQuery('');
  setLoadingResponse(true);

  try {
    const response = await fetch('http://127.0.0.1:5000/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
    });

    const responseData = await response.json();

    if (response.ok) {
      setChatHistory([...newChatHistory, { type: 'bot', text: responseData.response }]); // The type here is also correct
    } else {
      setChatHistory([...newChatHistory, { type: 'bot', text: `Error: ${responseData.error}` }]);
    }
  } catch (error) {
    setChatHistory([...newChatHistory, { type: 'bot', text: 'Failed to get a response from the server.' }]);
    console.error('Query failed:', error);
  } finally {
    setLoadingResponse(false);
  }
};

  return (
    <main className="flex min-h-screen flex-col items-center p-24">
      <h1 className="text-4xl font-bold mb-8">Multimodal RAG Demo</h1>

      {status === 'initial' && (
        <div className="flex flex-col items-center">
          <p className="mb-4">Upload a PDF to begin.</p>
          <input
            type="file"
            accept="application/pdf"
            onChange={handleFileChange}
            className="mb-4"
          />
          <button
            onClick={handleFileUpload}
            className="bg-blue-500 text-white px-4 py-2 rounded"
          >
            Upload and Process
          </button>
        </div>
      )}

      {status === 'uploading' && (
        <div className="text-center">
          <p className="text-blue-500">Processing document... This may take a few moments.</p>
        </div>
      )}

      {(status === 'ready' || chatHistory.length > 0) && (
        <div className="w-full max-w-2xl mt-8">
          <div className="border border-gray-300 p-4 rounded h-[50vh] overflow-y-auto mb-4">
            {chatHistory.map((msg, index) => (
              <div key={index} className={`mb-2 ${msg.type === 'user' ? 'text-right' : 'text-left'}`}>
                <span className={`inline-block px-4 py-2 rounded-lg ${msg.type === 'user' ? 'bg-blue-100 text-blue-800' : 'bg-gray-100 text-gray-800'}`}>
                  {msg.text}
                </span>
              </div>
            ))}
            {loadingResponse && (
              <div className="text-left">
                <span className="inline-block px-4 py-2 rounded-lg bg-gray-100 text-gray-500">
                  Thinking...
                </span>
              </div>
            )}
          </div>
          <form onSubmit={handleQuerySubmit} className="flex">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask a question about the document..."
              className="flex-grow border border-gray-300 rounded-l-lg px-4 py-2 focus:outline-none"
            />
            <button
              type="submit"
              className="bg-green-500 text-white px-6 py-2 rounded-r-lg"
              disabled={loadingResponse}
            >
              Ask
            </button>
          </form>
        </div>
      )}

      {status === 'error' && (
        <p className="text-red-500 mt-4">An error occurred. Please try uploading again.</p>
      )}
    </main>
  );
}