/**
 * Main App Layout
 * Integrates all components with workflow stepper
 * Implements responsive layout (1024px minimum)
 * Applies Google Slides color palette and typography
 * Displays inline errors near relevant steps
 * 
 * **Validates: Requirements 8.1, 8.2, 8.4, 8.5, 8.6, 8.7**
 */

import { useState, useRef } from 'react';
import { WorkflowStepper, WorkflowStep } from './components/WorkflowStepper';
import { SessionProvider, useSession } from './contexts/SessionContext';
import { JobUrlInput } from './components/JobUrlInput';
import ProfileUpload from './components/ProfileUpload';
import { ModelSelector, ModelConfig } from './components/ModelSelector';
import { CVPreview, CVPreviewHandle } from './components/CVPreview';
import ChatInterface from './components/ChatInterface';
import { apiClient } from './api/client';

function AppContent() {
  const { session, setCurrentStep } = useSession();
  const [completedSteps, setCompletedSteps] = useState<WorkflowStep[]>([]);
  const [errorSteps, setErrorSteps] = useState<WorkflowStep[]>([]);
  const [modelConfig, setModelConfig] = useState<ModelConfig | null>(null);
  const [isPushing, setIsPushing] = useState(false);
  const [pushError, setPushError] = useState<string | null>(null);
  const [pushSuccess, setPushSuccess] = useState(false);
  const cvPreviewRef = useRef<CVPreviewHandle>(null);

  // Handle step completion
  const handleStepComplete = (step: WorkflowStep) => {
    if (!completedSteps.includes(step)) {
      setCompletedSteps((prev) => [...prev, step]);
    }
    // Remove from error steps if it was there
    setErrorSteps((prev) => prev.filter((s) => s !== step));
  };

  // Handle step error
  const handleStepError = (step: WorkflowStep) => {
    if (!errorSteps.includes(step)) {
      setErrorSteps((prev) => [...prev, step]);
    }
  };

  // Step 1: Job URL Input - handled by JobUrlInput component
  // It automatically advances to step 2 on success

  // Step 2: Profile Upload
  const handleProfileUploadComplete = () => {
    handleStepComplete(2);
    setCurrentStep(3);
  };

  // Step 3: Model Selection
  const handleModelSelect = (config: ModelConfig) => {
    setModelConfig(config);
    handleStepComplete(3);
    setCurrentStep(4);
  };

  // Step 4: CV Generation
  const handleGenerateCV = async () => {
    if (!modelConfig) {
      handleStepError(4);
      return;
    }

    try {
      await cvPreviewRef.current?.generate(
        modelConfig.provider,
        modelConfig.modelName,
        modelConfig.apiKey,
        modelConfig.baseUrl
      );
      handleStepComplete(4);
      setCurrentStep(5);
    } catch (error) {
      handleStepError(4);
    }
  };

  // Step 5: Push to GitHub
  const handlePushToGitHub = async () => {
    setIsPushing(true);
    setPushError(null);
    setPushSuccess(false);

    try {
      const response = await apiClient.pushToGitHub();

      if (response.success) {
        setPushSuccess(true);
        handleStepComplete(5);
        // Don't auto-advance - let user decide if they want to refine
      } else {
        setPushError(response.error || 'Push failed');
        handleStepError(5);
      }
    } catch (error) {
      setPushError(error instanceof Error ? error.message : 'Failed to push to GitHub');
      handleStepError(5);
    } finally {
      setIsPushing(false);
    }
  };

  // Step 6: Chat Refinement
  const handleStartRefinement = () => {
    setCurrentStep(6);
    handleStepComplete(6);
  };

  const handleMarkAsFinal = () => {
    // User is done - could show a completion message
    alert('CV marked as final! You can now close this application.');
  };

  const handleChatPushComplete = (success: boolean) => {
    if (success) {
      setPushSuccess(true);
      setPushError(null);
    } else {
      setPushError('Auto-push after chat refinement failed');
    }
  };

  // Determine which step content to show
  const renderStepContent = () => {
    switch (session.currentStep) {
      case 1:
        return (
          <div className="space-y-6">
            <JobUrlInput />
          </div>
        );

      case 2:
        return (
          <div className="space-y-6">
            <ProfileUpload onUploadComplete={handleProfileUploadComplete} />
            
            {session.profileSections.length > 0 && (
              <div className="flex justify-end">
                <button
                  onClick={() => {
                    handleStepComplete(2);
                    setCurrentStep(3);
                  }}
                  className="px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover transition-colors"
                >
                  Continue to Model Selection →
                </button>
              </div>
            )}
          </div>
        );

      case 3:
        return (
          <div className="space-y-6">
            <ModelSelector onModelSelect={handleModelSelect} />
            
            {modelConfig && (
              <div className="flex justify-end">
                <button
                  onClick={() => {
                    handleStepComplete(3);
                    setCurrentStep(4);
                  }}
                  className="px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover transition-colors"
                >
                  Continue to CV Generation →
                </button>
              </div>
            )}
          </div>
        );

      case 4:
        return (
          <div className="space-y-6">
            <CVPreview ref={cvPreviewRef} />
            
            <div className="bg-surface border border-border rounded-lg p-6">
              <h3 className="text-lg font-semibold text-text-primary mb-4">
                Generate Your CV
              </h3>
              <p className="text-text-secondary mb-4">
                Ready to generate your tailored CV? This will use the job description and your profile
                to create an ATS-friendly LaTeX CV.
              </p>
              
              {session.jobTitle && session.company && (
                <div className="mb-4 p-3 bg-white border border-border rounded">
                  <p className="text-sm text-text-secondary">
                    <span className="font-medium text-text-primary">Job:</span> {session.jobTitle}
                  </p>
                  <p className="text-sm text-text-secondary">
                    <span className="font-medium text-text-primary">Company:</span> {session.company}
                  </p>
                </div>
              )}

              <button
                onClick={handleGenerateCV}
                disabled={!modelConfig}
                className="w-full px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Generate LaTeX CV
              </button>
            </div>

            {session.latexCV && (
              <div className="flex justify-end">
                <button
                  onClick={() => {
                    handleStepComplete(4);
                    setCurrentStep(5);
                  }}
                  className="px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover transition-colors"
                >
                  Continue to GitHub Push →
                </button>
              </div>
            )}
          </div>
        );

      case 5:
        return (
          <div className="space-y-6">
            <div className="bg-white border border-border rounded-lg p-6">
              <h2 className="text-xl font-semibold text-text-primary mb-4">
                Push to GitHub / Overleaf
              </h2>

              <p className="text-text-secondary mb-4">
                Your CV will be committed and pushed to your GitHub repository that is linked to your
                Overleaf project via Overleaf's Git integration.
              </p>

              {session.cvFilename && (
                <div className="mb-4 p-3 bg-surface border border-border rounded">
                  <p className="text-sm text-text-secondary">
                    <span className="font-medium text-text-primary">CV File:</span> {session.cvFilename}
                  </p>
                </div>
              )}

              {/* Push Error */}
              {pushError && (
                <div className="mb-4 p-4 bg-red-50 border border-google-red rounded-lg">
                  <div className="flex items-start">
                    <svg
                      className="w-5 h-5 text-google-red flex-shrink-0 mt-0.5 mr-2"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <div>
                      <p className="text-google-red font-medium">Push Failed</p>
                      <p className="text-text-secondary text-sm mt-1">{pushError}</p>
                    </div>
                  </div>
                </div>
              )}

              {/* Push Success */}
              {pushSuccess && (
                <div className="mb-4 p-4 bg-green-50 border border-google-green rounded-lg">
                  <div className="flex items-start">
                    <svg
                      className="w-5 h-5 text-google-green flex-shrink-0 mt-0.5 mr-2"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <div>
                      <p className="text-google-green font-medium">✓ Pushed successfully</p>
                      <p className="text-text-secondary text-sm mt-1">
                        Your CV has been pushed to GitHub and will sync to Overleaf automatically.
                      </p>
                    </div>
                  </div>
                </div>
              )}

              <button
                onClick={handlePushToGitHub}
                disabled={isPushing || !session.latexCV}
                className="w-full px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                {isPushing ? (
                  <span className="flex items-center justify-center">
                    <svg
                      className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                      xmlns="http://www.w3.org/2000/svg"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                      ></circle>
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      ></path>
                    </svg>
                    Pushing to GitHub...
                  </span>
                ) : (
                  'Push to GitHub'
                )}
              </button>

              {pushSuccess && (
                <div className="mt-6 pt-6 border-t border-border">
                  <h3 className="text-lg font-medium text-text-primary mb-3">
                    Does the CV need changes?
                  </h3>
                  <div className="flex gap-3">
                    <button
                      onClick={handleStartRefinement}
                      className="flex-1 px-6 py-3 bg-google-blue text-white rounded-lg font-medium hover:bg-google-blue-hover transition-colors"
                    >
                      Yes, refine it
                    </button>
                    <button
                      onClick={handleMarkAsFinal}
                      className="flex-1 px-6 py-3 bg-surface text-text-primary border border-border rounded-lg font-medium hover:bg-gray-100 transition-colors"
                    >
                      No, it's final
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        );

      case 6:
        return (
          <div className="space-y-6">
            <div className="bg-white border border-border rounded-lg p-6">
              {modelConfig ? (
                <ChatInterface
                  provider={modelConfig.provider}
                  modelName={modelConfig.modelName}
                  apiKey={modelConfig.apiKey}
                  baseUrl={modelConfig.baseUrl}
                  onPushComplete={handleChatPushComplete}
                />
              ) : (
                <div className="text-center py-8">
                  <p className="text-text-secondary">
                    Model configuration not found. Please go back to step 3.
                  </p>
                </div>
              )}
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="mb-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-2xl sm:text-3xl font-semibold text-text-primary">
            AI CV Builder
          </h1>
          <p className="text-text-secondary mt-2 text-sm sm:text-base">
            Generate tailored, ATS-friendly CVs powered by AI
          </p>
        </div>
      </header>

      {/* Workflow Stepper */}
      <WorkflowStepper
        currentStep={session.currentStep}
        completedSteps={completedSteps}
        errorSteps={errorSteps}
      />

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="max-w-4xl mx-auto">
          {renderStepContent()}
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-16 border-t border-border py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-text-secondary text-sm">
            AI CV Builder - Powered by LangChain
          </p>
        </div>
      </footer>
    </div>
  );
}

function App() {
  return (
    <SessionProvider>
      <AppContent />
    </SessionProvider>
  );
}

export default App;
