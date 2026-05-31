/**
 * WorkflowStepper Demo Component
 * Demonstrates all possible states of the WorkflowStepper component
 */

import React, { useState } from 'react';
import { WorkflowStepper, WorkflowStep } from './WorkflowStepper';

export const WorkflowStepperDemo: React.FC = () => {
  const [currentStep, setCurrentStep] = useState<WorkflowStep>(1);
  const [completedSteps, setCompletedSteps] = useState<WorkflowStep[]>([]);
  const [errorSteps, setErrorSteps] = useState<WorkflowStep[]>([]);

  const scenarios = [
    {
      name: 'Initial State',
      currentStep: 1 as WorkflowStep,
      completedSteps: [],
      errorSteps: [],
    },
    {
      name: 'Mid-Workflow',
      currentStep: 3 as WorkflowStep,
      completedSteps: [1, 2] as WorkflowStep[],
      errorSteps: [],
    },
    {
      name: 'With Error',
      currentStep: 2 as WorkflowStep,
      completedSteps: [1] as WorkflowStep[],
      errorSteps: [2] as WorkflowStep[],
    },
    {
      name: 'Near Completion',
      currentStep: 5 as WorkflowStep,
      completedSteps: [1, 2, 3, 4] as WorkflowStep[],
      errorSteps: [],
    },
    {
      name: 'Final Step',
      currentStep: 6 as WorkflowStep,
      completedSteps: [1, 2, 3, 4, 5] as WorkflowStep[],
      errorSteps: [],
    },
    {
      name: 'All Complete',
      currentStep: 6 as WorkflowStep,
      completedSteps: [1, 2, 3, 4, 5, 6] as WorkflowStep[],
      errorSteps: [],
    },
  ];

  const applyScenario = (scenario: typeof scenarios[0]) => {
    setCurrentStep(scenario.currentStep);
    setCompletedSteps(scenario.completedSteps);
    setErrorSteps(scenario.errorSteps);
  };

  const toggleCompleted = (step: WorkflowStep) => {
    setCompletedSteps((prev) =>
      prev.includes(step) ? prev.filter((s) => s !== step) : [...prev, step]
    );
  };

  const toggleError = (step: WorkflowStep) => {
    setErrorSteps((prev) =>
      prev.includes(step) ? prev.filter((s) => s !== step) : [...prev, step]
    );
  };

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-7xl mx-auto px-8 py-8">
        <h1 className="text-3xl font-semibold text-text-primary mb-2">
          WorkflowStepper Demo
        </h1>
        <p className="text-text-secondary mb-8">
          Interactive demonstration of the WorkflowStepper component states
        </p>

        {/* Current Stepper */}
        <div className="mb-8 border border-border rounded-lg overflow-hidden">
          <WorkflowStepper
            currentStep={currentStep}
            completedSteps={completedSteps}
            errorSteps={errorSteps}
          />
        </div>

        {/* Controls */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Scenario Presets */}
          <div className="bg-surface border border-border rounded-lg p-6">
            <h2 className="text-lg font-medium text-text-primary mb-4">
              Scenario Presets
            </h2>
            <div className="space-y-2">
              {scenarios.map((scenario) => (
                <button
                  key={scenario.name}
                  onClick={() => applyScenario(scenario)}
                  className="w-full px-4 py-2 text-left rounded border border-border bg-white hover:border-google-blue hover:bg-surface transition-colors"
                >
                  <div className="font-medium text-text-primary">{scenario.name}</div>
                  <div className="text-sm text-text-secondary mt-1">
                    Step {scenario.currentStep}
                    {scenario.completedSteps.length > 0 &&
                      ` • ${scenario.completedSteps.length} completed`}
                    {scenario.errorSteps.length > 0 &&
                      ` • ${scenario.errorSteps.length} error`}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Manual Controls */}
          <div className="bg-surface border border-border rounded-lg p-6">
            <h2 className="text-lg font-medium text-text-primary mb-4">
              Manual Controls
            </h2>

            {/* Current Step Selector */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-text-primary mb-2">
                Current Step
              </label>
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5, 6].map((step) => (
                  <button
                    key={step}
                    onClick={() => setCurrentStep(step as WorkflowStep)}
                    className={`flex-1 px-3 py-2 rounded border transition-colors ${
                      currentStep === step
                        ? 'bg-google-blue text-white border-google-blue'
                        : 'bg-white text-text-primary border-border hover:border-google-blue'
                    }`}
                  >
                    {step}
                  </button>
                ))}
              </div>
            </div>

            {/* Completed Steps */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-text-primary mb-2">
                Completed Steps
              </label>
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5, 6].map((step) => (
                  <button
                    key={step}
                    onClick={() => toggleCompleted(step as WorkflowStep)}
                    className={`flex-1 px-3 py-2 rounded border transition-colors ${
                      completedSteps.includes(step as WorkflowStep)
                        ? 'bg-google-green text-white border-google-green'
                        : 'bg-white text-text-primary border-border hover:border-google-green'
                    }`}
                  >
                    {step}
                  </button>
                ))}
              </div>
            </div>

            {/* Error Steps */}
            <div>
              <label className="block text-sm font-medium text-text-primary mb-2">
                Error Steps
              </label>
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5, 6].map((step) => (
                  <button
                    key={step}
                    onClick={() => toggleError(step as WorkflowStep)}
                    className={`flex-1 px-3 py-2 rounded border transition-colors ${
                      errorSteps.includes(step as WorkflowStep)
                        ? 'bg-google-red text-white border-google-red'
                        : 'bg-white text-text-primary border-border hover:border-google-red'
                    }`}
                  >
                    {step}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* State Display */}
        <div className="mt-6 bg-surface border border-border rounded-lg p-6">
          <h2 className="text-lg font-medium text-text-primary mb-4">
            Current State
          </h2>
          <pre className="text-sm text-text-secondary font-mono bg-white border border-border rounded p-4 overflow-x-auto">
            {JSON.stringify(
              {
                currentStep,
                completedSteps,
                errorSteps,
              },
              null,
              2
            )}
          </pre>
        </div>
      </div>
    </div>
  );
};

export default WorkflowStepperDemo;
