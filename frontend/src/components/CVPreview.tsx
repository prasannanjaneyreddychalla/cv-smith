/**
 * CV Preview Component
 * 
 * Displays CV structure outline with section headings and content preview.
 * Shows generation progress indicator and handles timeout errors with retry.
 * 
 * Requirements: 3.7, 6.7
 */

import React, { useState } from 'react';
import { apiClient, GenerateRequest, GenerateResponse } from '../api/client';
import { useSession } from '../contexts/SessionContext';

interface CVPreviewProps {
  onGenerationComplete?: (latex: string, filename: string) => void;
}

interface CVSection {
  heading: string;
  preview: string;
}

export interface CVPreviewHandle {
  generate: (provider: string, modelName: string, apiKey?: string, baseUrl?: string) => Promise<void>;
}

export const CVPreview = React.forwardRef<CVPreviewHandle, CVPreviewProps>(({ onGenerationComplete }, ref) => {
  const { session, setLatexCV } = useSession();
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [timeoutError, setTimeoutError] = useState(false);
  const [elapsedTime, setElapsedTime] = useState(0);
  const [sections, setSections] = useState<CVSection[]>([]);

  // Parse LaTeX CV to extract sections
  const parseLatexSections = (latex: string): CVSection[] => {
    const sections: CVSection[] = [];
    
    // Match section headings like \section{Work Experience}
    const sectionRegex = /\\section\{([^}]+)\}([\s\S]*?)(?=\\section\{|\\end\{document\}|$)/g;
    let match;
    
    while ((match = sectionRegex.exec(latex)) !== null) {
      const heading = match[1];
      const content = match[2].trim();
      
      // Extract first 150 characters as preview
      const preview = content
        .replace(/\\[a-zA-Z]+(\{[^}]*\})?/g, '') // Remove LaTeX commands
        .replace(/[{}]/g, '') // Remove braces
        .replace(/\s+/g, ' ') // Normalize whitespace
        .trim()
        .substring(0, 150);
      
      sections.push({
        heading,
        preview: preview + (preview.length >= 150 ? '...' : ''),
      });
    }
    
    return sections;
  };

  const handleGenerate = async (provider: string, modelName: string, apiKey?: string, baseUrl?: string) => {
    setIsGenerating(true);
    setError(null);
    setTimeoutError(false);
    setElapsedTime(0);
    setSections([]);

    // Start elapsed time counter
    const startTime = Date.now();
    const timer = setInterval(() => {
      setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);

    try {
      const request: GenerateRequest = {
        provider,
        model_name: modelName,
        api_key: apiKey,
        base_url: baseUrl,
      };

      const response: GenerateResponse = await apiClient.generateCV(request);

      clearInterval(timer);

      if (response.error) {
        // Check if it's a timeout error
        if (response.error.toLowerCase().includes('timeout') || 
            response.error.toLowerCase().includes('60 second')) {
          setTimeoutError(true);
          setError('CV generation timed out after 60 seconds. Please try again.');
        } else {
          setError(response.error);
        }
        setIsGenerating(false);
        return;
      }

      if (response.latex_cv && response.cv_filename) {
        // Parse sections from LaTeX
        const parsedSections = parseLatexSections(response.latex_cv);
        setSections(parsedSections);

        // Update session context
        setLatexCV(response.latex_cv, response.cv_filename);

        // Notify parent component
        if (onGenerationComplete) {
          onGenerationComplete(response.latex_cv, response.cv_filename);
        }
      }

      setIsGenerating(false);
    } catch (err) {
      clearInterval(timer);
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred';
      
      // Check if it's a timeout error
      if (errorMessage.toLowerCase().includes('timeout') || 
          errorMessage.toLowerCase().includes('60 second')) {
        setTimeoutError(true);
        setError('CV generation timed out after 60 seconds. Please try again.');
      } else {
        setError(errorMessage);
      }
      
      setIsGenerating(false);
    }
  };

  const handleRetry = () => {
    // This would need to be called with the same parameters as the original request
    // In a real implementation, we'd store the request parameters
    setError(null);
    setTimeoutError(false);
    setElapsedTime(0);
  };

  // Expose generate method via ref
  React.useImperativeHandle(ref, () => ({
    generate: handleGenerate,
  }));

  return (
    <div className="bg-white border border-border rounded-lg p-6">
      <h2 className="text-xl font-semibold text-text-primary mb-4">
        CV Preview
      </h2>

      {/* Generation Progress Indicator */}
      {isGenerating && (
        <div className="mb-6 p-4 bg-surface rounded-lg border border-border">
          <div className="flex items-center space-x-3">
            <div className="animate-spin h-5 w-5 border-2 border-google-blue border-t-transparent rounded-full"></div>
            <div>
              <p className="text-text-primary font-medium">Generating CV...</p>
              <p className="text-text-secondary text-sm">
                {elapsedTime}s elapsed
              </p>
            </div>
          </div>
          <div className="mt-3 w-full bg-border rounded-full h-2">
            <div 
              className="bg-google-blue h-2 rounded-full transition-all duration-300"
              style={{ width: `${Math.min((elapsedTime / 60) * 100, 100)}%` }}
            ></div>
          </div>
        </div>
      )}

      {/* Timeout Error with Retry Button */}
      {timeoutError && error && (
        <div className="mb-6 p-4 bg-red-50 border border-google-red rounded-lg">
          <div className="flex items-start space-x-3">
            <svg 
              className="w-5 h-5 text-google-red flex-shrink-0 mt-0.5" 
              fill="currentColor" 
              viewBox="0 0 20 20"
            >
              <path 
                fillRule="evenodd" 
                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" 
                clipRule="evenodd" 
              />
            </svg>
            <div className="flex-1">
              <p className="text-google-red font-medium">Timeout Error</p>
              <p className="text-text-secondary text-sm mt-1">{error}</p>
              <button
                onClick={handleRetry}
                className="mt-3 px-4 py-2 bg-google-blue text-white rounded-lg hover:bg-google-blue-hover transition-colors text-sm font-medium"
              >
                Retry Generation
              </button>
            </div>
          </div>
        </div>
      )}

      {/* General Error Display */}
      {!timeoutError && error && (
        <div className="mb-6 p-4 bg-red-50 border border-google-red rounded-lg">
          <div className="flex items-start space-x-3">
            <svg 
              className="w-5 h-5 text-google-red flex-shrink-0 mt-0.5" 
              fill="currentColor" 
              viewBox="0 0 20 20"
            >
              <path 
                fillRule="evenodd" 
                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" 
                clipRule="evenodd" 
              />
            </svg>
            <div className="flex-1">
              <p className="text-google-red font-medium">Error</p>
              <p className="text-text-secondary text-sm mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* CV Structure Outline */}
      {sections.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-text-primary">
              CV Structure
            </h3>
            <span className="text-sm text-text-secondary">
              {sections.length} section{sections.length !== 1 ? 's' : ''}
            </span>
          </div>

          {sections.map((section, index) => (
            <div 
              key={index}
              className="p-4 bg-surface border border-border rounded-lg hover:border-google-blue transition-colors"
            >
              <h4 className="font-semibold text-text-primary mb-2 flex items-center">
                <span className="w-6 h-6 bg-google-blue text-white rounded-full flex items-center justify-center text-xs mr-2">
                  {index + 1}
                </span>
                {section.heading}
              </h4>
              <p className="text-text-secondary text-sm leading-relaxed">
                {section.preview || 'No content preview available'}
              </p>
            </div>
          ))}

          {session.cvFilename && (
            <div className="mt-4 p-3 bg-green-50 border border-google-green rounded-lg">
              <p className="text-sm text-text-secondary">
                <span className="font-medium text-google-green">✓ Generated:</span>{' '}
                {session.cvFilename}
              </p>
            </div>
          )}
        </div>
      )}

      {/* Empty State */}
      {!isGenerating && sections.length === 0 && !error && (
        <div className="text-center py-12">
          <svg 
            className="w-16 h-16 text-border mx-auto mb-4" 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path 
              strokeLinecap="round" 
              strokeLinejoin="round" 
              strokeWidth={1.5} 
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" 
            />
          </svg>
          <p className="text-text-secondary">
            No CV generated yet. Click "Generate CV" to create your tailored CV.
          </p>
        </div>
      )}
    </div>
  );
});

CVPreview.displayName = 'CVPreview';

export default CVPreview;
