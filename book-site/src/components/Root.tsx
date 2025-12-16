import React from 'react';
import RAGChatbotWidget from './RAGChatbotWidget';

// Root component that will be included on all pages
export default function Root({children}) {
  return (
    <>
      {children}
      <RAGChatbotWidget />
    </>
  );
}