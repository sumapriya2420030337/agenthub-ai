import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { Toaster } from 'sonner';
import App from './App';
import { DemoModeProvider } from './context/DemoModeContext';
import './styles/globals.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <DemoModeProvider>
        <App />
        <Toaster position="top-right" richColors closeButton />
      </DemoModeProvider>
    </BrowserRouter>
  </React.StrictMode>,
);
