/**
 * WorkflowStepper component
 * Displays 6-step workflow with active/completed/pending states
 * Google Slides-inspired styling with Tailwind CSS
 * 
 * **Validates: Requirements 8.2, 8.3**
 */

import React from 'react';

export type WorkflowStep = 1 | 2 | 3 | 4 | 5 | 6;

interface WorkflowStepperProps {
  currentStep: WorkflowStep;
  completedSteps?: WorkflowStep[];
  errorSteps?: WorkflowStep[];
}

interface StepConfig {
  id: WorkflowStep;
  label: string;
  shortLabel: string;
}

const WORKFLOW_STEPS: StepConfig[] = [
  { id: 1, label: 'Job URL Input', shortLabel: 'Job URL' },
  { id: 2, label: 'Profile Upload', shortLabel: 'Profile' },
  { id: 3, label: 'Model Selection', shortLabel: 'Model' },
  { id: 4, label: 'CV Generation', shortLabel: 'Generate' },
  { id: 5, label: 'GitHub Push', shortLabel: 'Push' },
  { id: 6, label: 'Chat Refinement', shortLabel: 'Refine' },
];

export const WorkflowStepper: React.FC<WorkflowStepperProps> = ({
  currentStep,
  completedSteps = [],
  errorSteps = [],
}) => {
  const getStepState = (stepId: WorkflowStep): 'completed' | 'active' | 'error' | 'pending' => {
    if (errorSteps.includes(stepId)) return 'error';
    if (completedSteps.includes(stepId)) return 'completed';
    if (stepId === currentStep) return 'active';
    return 'pending';
  };

  const getStepStyles = (state: 'completed' | 'active' | 'error' | 'pending') => {
    switch (state) {
      case 'completed':
        return {
          circle: 'bg-google-green text-white border-google-green',
          label: 'text-text-secondary',
          connector: 'bg-google-green',
        };
      case 'active':
        return {
          circle: 'bg-google-blue text-white border-google-blue',
          label: 'text-google-blue font-medium',
          connector: 'bg-border',
        };
      case 'error':
        return {
          circle: 'bg-google-red text-white border-google-red',
          label: 'text-google-red',
          connector: 'bg-border',
        };
      case 'pending':
        return {
          circle: 'bg-white text-text-secondary border-border',
          label: 'text-text-secondary',
          connector: 'bg-border',
        };
    }
  };

  const renderStepIcon = (state: 'completed' | 'active' | 'error' | 'pending', stepNumber: number) => {
    if (state === 'completed') {
      return (
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
        </svg>
      );
    }
    if (state === 'error') {
      return (
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
        </svg>
      );
    }
    return <span className="text-sm font-medium">{stepNumber}</span>;
  };

  return (
    <div className="w-full bg-white border-b border-border py-6 px-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between">
          {WORKFLOW_STEPS.map((step, index) => {
            const state = getStepState(step.id);
            const styles = getStepStyles(state);
            const isLastStep = index === WORKFLOW_STEPS.length - 1;

            return (
              <React.Fragment key={step.id}>
                {/* Step Item */}
                <div className="flex flex-col items-center flex-shrink-0">
                  {/* Circle with number or icon */}
                  <div
                    className={`
                      w-10 h-10 rounded-full border-2 flex items-center justify-center
                      transition-all duration-200
                      ${styles.circle}
                    `}
                  >
                    {renderStepIcon(state, step.id)}
                  </div>
                  
                  {/* Step Label */}
                  <div className="mt-2 text-center">
                    <div className={`text-sm transition-colors duration-200 ${styles.label}`}>
                      <span className="hidden lg:inline">{step.label}</span>
                      <span className="lg:hidden">{step.shortLabel}</span>
                    </div>
                  </div>
                </div>

                {/* Connector Line */}
                {!isLastStep && (
                  <div className="flex-1 mx-2 lg:mx-4">
                    <div className={`h-0.5 transition-colors duration-200 ${styles.connector}`} />
                  </div>
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default WorkflowStepper;
