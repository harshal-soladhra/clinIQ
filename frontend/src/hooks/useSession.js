import { useState, useEffect, useCallback } from 'react';

/**
 * Custom hook for session memory management.
 * 
 * Requirements:
 * - On first load, generate a random sessionId using crypto.randomUUID()
 * - Store sessionId in sessionStorage (not localStorage)
 * - Store conversation history as React state (array of messages)
 * - If tab is refreshed, sessionId resets and messages clear automatically (achieved by not checking sessionStorage for existing sessionId on mount)
 */
export const useSession = () => {
    const [sessionId, setSessionId] = useState('');
    const [messages, setMessages] = useState([]);

    useEffect(() => {
        // Generate a new sessionId on every mount (refreshes reset the state)
        const newId = crypto.randomUUID();
        setSessionId(newId);
        // Store in sessionStorage as requested
        sessionStorage.setItem('clinIQ_sessionId', newId);
        
        // Clear messages on mount (covers refresh requirement)
        setMessages([]);

        // Cleanup: optionally clear on unmount if needed, 
        // but the requirement is "on refresh then session removed"
        return () => {
            sessionStorage.removeItem('clinIQ_sessionId');
        };
    }, []);

    const addMessage = useCallback((role, content, sources = [], is_medical = true) => {
        setMessages(prev => [...prev, { role, content, sources, is_medical, timestamp: new Date().toISOString() }]);
    }, []);

    const clearSession = useCallback(() => {
        const newId = crypto.randomUUID();
        setSessionId(newId);
        sessionStorage.setItem('clinIQ_sessionId', newId);
        setMessages([]);
    }, []);

    const getHistory = useCallback(() => {
        // Returns last 10 messages only for API calls
        return messages.slice(-10).map(msg => ({
            role: msg.role,
            content: msg.content
        }));
    }, [messages]);

    return {
        sessionId,
        messages,
        addMessage,
        clearSession,
        getHistory
    };
};
