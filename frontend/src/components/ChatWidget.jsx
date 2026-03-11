import React, { useState, useEffect, useRef } from 'react';
import { useSession } from '../hooks/useSession';

const ChatWidget = () => {
    const { messages, addMessage, getHistory } = useSession();
    const [isOpen, setIsOpen] = useState(false);
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [unreadCount, setUnreadCount] = useState(0);
    const scrollRef = useRef(null);

    // Auto-scroll to bottom
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages, isLoading]);

    // Handle unread count
    useEffect(() => {
        if (isOpen) {
            setUnreadCount(0);
        }
    }, [isOpen]);

    // Initial message
    useEffect(() => {
        if (messages.length === 0 && isOpen) {
            addMessage('assistant', "👋 Hi! I'm ClinIQ Assistant.\nAsk me any general medical question — I'll answer from verified WHO & NIH guidelines.\n⚠️ I don't provide personal diagnoses. Always consult a doctor.");
        }
    }, [isOpen, messages.length, addMessage]);

    const handleSend = async (e) => {
        if (e) e.preventDefault();
        if (!inputValue.trim() || isLoading) return;

        const userMsg = inputValue;
        setInputValue('');
        addMessage('user', userMsg);
        setIsLoading(true);

        try {
            const history = getHistory();
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: userMsg,
                    conversation_history: history
                })
            });

            const data = await response.json();
            addMessage('assistant', data.answer, data.sources, data.is_medical);
            
            if (!isOpen) {
                setUnreadCount(prev => prev + 1);
            }
        } catch (error) {
            console.error('Chat Error:', error);
            addMessage('assistant', "Sorry, I'm having trouble connecting to the server. Please check your connection and try again.", [], true);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="fixed bottom-6 right-6 z-[9999] font-sans">
            {/* Chat Panel */}
            <div className={`absolute bottom-[70px] right-0 w-[340px] h-[460px] bg-white rounded-2xl shadow-2xl flex flex-col overflow-hidden transition-all duration-300 transform ${isOpen ? 'translate-y-0 opacity-100' : 'translate-y-10 opacity-0 pointer-events-none'}`}>
                {/* Header */}
                <div className="bg-[#2563EB] p-4 flex items-center justify-between text-white">
                    <div className="flex items-center gap-2">
                        <span className="text-xl">🏥</span>
                        <div>
                            <div className="font-bold text-sm">ClinIQ Assistant</div>
                            <div className="flex items-center gap-1 text-[10px] opacity-90">
                                <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
                                Online
                            </div>
                        </div>
                    </div>
                    <button onClick={() => setIsOpen(false)} className="hover:bg-white/20 p-1 rounded-full transition-colors">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Message Area */}
                <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 flex flex-col gap-3 bg-slate-50">
                    {messages.map((msg, idx) => (
                        <div key={idx} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                            <div className={`max-w-[85%] p-3 rounded-2xl text-sm shadow-sm ${
                                msg.role === 'user' 
                                ? 'bg-[#2563EB] text-white rounded-tr-none' 
                                : `bg-white border border-slate-200 text-slate-800 rounded-tl-none ${msg.is_medical === false ? 'border-orange-200 bg-orange-50' : ''}`
                            }`}>
                                <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                            </div>
                            {msg.sources && msg.sources.length > 0 && (
                                <div className="flex flex-wrap gap-1 mt-1">
                                    {msg.sources.map((s, i) => (
                                        <span key={i} className="text-[10px] bg-slate-200 text-slate-600 px-2 py-0.5 rounded-full border border-slate-300">
                                            {s.document}
                                        </span>
                                    ))}
                                </div>
                            )}
                        </div>
                    ))}
                    {isLoading && (
                        <div className="flex items-start">
                            <div className="bg-white border border-slate-200 p-3 rounded-2xl rounded-tl-none flex gap-1">
                                <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce"></div>
                                <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>
                                <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>
                            </div>
                        </div>
                    )}
                </div>

                {/* Input Bar */}
                <form onSubmit={handleSend} className="p-3 bg-white border-t border-slate-100 flex gap-2">
                    <input
                        type="text"
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        placeholder="Ask a medical question..."
                        disabled={isLoading}
                        className="flex-1 bg-slate-100 border-none rounded-xl px-4 py-2 text-sm focus:ring-2 focus:ring-[#2563EB] outline-none transition-all disabled:opacity-50"
                    />
                    <button
                        type="submit"
                        disabled={isLoading || !inputValue.trim()}
                        className="bg-[#2563EB] text-white p-2 rounded-xl hover:bg-blue-700 transition-colors disabled:opacity-50 shadow-md"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                        </svg>
                    </button>
                </form>
            </div>

            {/* Floating Button */}
            <button
                onClick={() => setIsOpen(!isOpen)}
                className={`relative w-14 h-14 bg-[#2563EB] rounded-full shadow-lg flex items-center justify-center text-2xl transition-all duration-300 hover:scale-110 active:scale-95 z-50 ${!isOpen ? 'animate-pulse ring-4 ring-blue-400/30' : ''}`}
            >
                <span className="transform transition-transform duration-300">{isOpen ? '✕' : '🏥'}</span>
                
                {unreadCount > 0 && !isOpen && (
                    <span className="absolute -top-1 -right-1 bg-red-500 text-white text-[10px] font-bold w-5 h-5 rounded-full flex items-center justify-center ring-2 ring-white">
                        {unreadCount}
                    </span>
                )}
            </button>
        </div>
    );
};

export default ChatWidget;
