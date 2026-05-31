/**
 * Example usage of CVPreview component
 * 
 * This file demonstrates how to integrate the CVPreview component
 * into the main application workflow.
 */

import React, { useRef } from 'react';
import { CVPreview, CVPreviewHandle } from './CVPreview';
import { SessionProvider } from '../contexts/SessionContext';

export const CVPreviewExample: React.FC = () => {
  const cvPreviewRef = useRef<CVPreviewHandle>(null);

  const handleGenerateClick = async () => {
    // Example: Generate CV using OpenAI GPT-4o
    if (cvPreviewRef.current) {
      await cvPreviewRef.current.generate(
        'openai',
        'gpt-4o',
        'your-api-key-here'
      );
    }
  };

  const handleGenerationComplete = (latex: string, filename: string) => {
    console.log('CV generated successfully!');
    console.log('Filename:', filename);
    console.log('LaTeX length:', latex.length);
    
    // You can now proceed to the next step (e.g., push to GitHub)
  };

  return (
    <SessionProvider>
      <div className="max-w-4xl mx-auto p-8">
        <h1 className="text-2xl font-semibold mb-6">CV Generation Example</h1>
        
        {/* Generate Button */}
        <div className="mb-6">
          <button
            onClick={handleGenerateClick}
            className="px-6 py-3 bg-google-blue text-white rounded-lg hover:bg-google-blue-hover transition-colors font-medium"
          >
            Generate CV
          </button>
        </div>

        {/* CV Preview Component */}
        <CVPreview
          ref={cvPreviewRef}
          onGenerationComplete={handleGenerationComplete}
        />
      </div>
    </SessionProvider>
  );
};

/**
 * Integration Notes:
 * 
 * 1. The CVPreview component should be used within a SessionProvider context
 * 2. Use a ref to access the generate() method programmatically
 * 3. The generate() method accepts:
 *    - provider: 'openai' | 'anthropic' | 'ollama' | 'custom'
 *    - modelName: string (e.g., 'gpt-4o', 'claude-3-5-sonnet')
 *    - apiKey?: string (optional, for API-based providers)
 *    - baseUrl?: string (optional, for custom endpoints)
 * 
 * 4. The onGenerationComplete callback is called when generation succeeds
 * 5. Timeout errors (60 seconds) are automatically detected and displayed with retry button
 * 6. The component parses LaTeX sections and displays a structured preview
 * 7. Progress indicator shows elapsed time and a progress bar
 * 
 * Example LaTeX Section Parsing:
 * 
 * Input LaTeX:
 *   \section{Work Experience}
 *   Software Engineer at Tech Corp (2020-2023)
 *   Developed web applications...
 * 
 * Parsed Output:
 *   {
 *     heading: "Work Experience",
 *     preview: "Software Engineer at Tech Corp (2020-2023) Developed web applications..."
 *   }
 */
