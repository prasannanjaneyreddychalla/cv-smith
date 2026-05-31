/**
 * Session context for managing active CV generation session
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import { apiClient, JobDescription } from '../api/client';

interface SessionState {
  sessionId: string | null;
  jobDescription: JobDescription | null;
  jobTitle: string | null;
  company: string | null;
  profileSections: string[];
  latexCV: string | null;
  cvFilename: string | null;
  currentStep: number;
  hasActiveJob: boolean;
}

interface SessionContextType {
  session: SessionState;
  setJobDescription: (job: JobDescription, title: string, company: string) => void;
  setProfileSections: (sections: string[]) => void;
  setLatexCV: (latex: string, filename: string) => void;
  setCurrentStep: (step: number) => void;
  resetSession: () => Promise<void>;
  refreshSession: () => Promise<void>;
}

const SessionContext = createContext<SessionContextType | undefined>(undefined);

const initialState: SessionState = {
  sessionId: null,
  jobDescription: null,
  jobTitle: null,
  company: null,
  profileSections: [],
  latexCV: null,
  cvFilename: null,
  currentStep: 1,
  hasActiveJob: false,
};

export const SessionProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [session, setSession] = useState<SessionState>(initialState);

  const refreshSession = async () => {
    try {
      const sessionData = await apiClient.getSession();
      setSession((prev) => ({
        ...prev,
        sessionId: sessionData.session_id,
        hasActiveJob: sessionData.has_job,
      }));
    } catch (error) {
      console.error('Failed to refresh session:', error);
    }
  };

  useEffect(() => {
    refreshSession();
  }, []);

  const setJobDescription = (job: JobDescription, title: string, company: string) => {
    setSession((prev) => ({
      ...prev,
      jobDescription: job,
      jobTitle: title,
      company: company,
      hasActiveJob: true,
    }));
  };

  const setProfileSections = (sections: string[]) => {
    setSession((prev) => ({
      ...prev,
      profileSections: sections,
    }));
  };

  const setLatexCV = (latex: string, filename: string) => {
    setSession((prev) => ({
      ...prev,
      latexCV: latex,
      cvFilename: filename,
    }));
  };

  const setCurrentStep = (step: number) => {
    setSession((prev) => ({
      ...prev,
      currentStep: step,
    }));
  };

  const resetSession = async () => {
    await apiClient.resetSession();
    setSession(initialState);
  };

  return (
    <SessionContext.Provider
      value={{
        session,
        setJobDescription,
        setProfileSections,
        setLatexCV,
        setCurrentStep,
        resetSession,
        refreshSession,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
};

export const useSession = () => {
  const context = useContext(SessionContext);
  if (!context) {
    throw new Error('useSession must be used within SessionProvider');
  }
  return context;
};
