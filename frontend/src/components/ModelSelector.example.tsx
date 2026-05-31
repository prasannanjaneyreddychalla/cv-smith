/**
 * Example usage of ModelSelector component
 * 
 * This file demonstrates how to integrate the ModelSelector component
 * into your application.
 */

import React, { useState } from 'react';
import { ModelSelector, ModelConfig } from './ModelSelector';

export const ModelSelectorExample: React.FC = () => {
  const [selectedConfig, setSelectedConfig] = useState<ModelConfig | null>(null);
  const [isConfigured, setIsConfigured] = useState(false);
  const [isDisabled, setIsDisabled] = useState(false);

  const handleModelSelect = (config: ModelConfig) => {
    console.log('Model configuration selected:', config);
    setSelectedConfig(config);
    setIsConfigured(true);
  };

  const handleReset = () => {
    setSelectedConfig(null);
    setIsConfigured(false);
  };

  return (
    <div className="max-w-2xl mx-auto p-8">
      <h1 className="text-2xl font-semibold text-text-primary mb-6">
        Model Selector Example
      </h1>

      <div className="mb-4 flex gap-4">
        <button
          onClick={() => setIsDisabled(!isDisabled)}
          className="px-4 py-2 bg-surface border border-border rounded-md text-text-primary hover:bg-gray-100"
        >
          {isDisabled ? 'Enable' : 'Disable'} Component
        </button>
        {isConfigured && (
          <button
            onClick={handleReset}
            className="px-4 py-2 bg-google-red text-white rounded-md hover:bg-red-700"
          >
            Reset Configuration
          </button>
        )}
      </div>

      <ModelSelector 
        onModelSelect={handleModelSelect}
        disabled={isDisabled}
      />

      {isConfigured && selectedConfig && (
        <div className="mt-6 p-4 bg-surface border border-border rounded-lg">
          <h3 className="text-lg font-medium text-text-primary mb-2">
            Selected Configuration
          </h3>
          <dl className="space-y-2">
            <div>
              <dt className="text-sm font-medium text-text-secondary">Provider:</dt>
              <dd className="text-sm text-text-primary">{selectedConfig.provider}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-text-secondary">Model:</dt>
              <dd className="text-sm text-text-primary">{selectedConfig.modelName}</dd>
            </div>
            {selectedConfig.baseUrl && (
              <div>
                <dt className="text-sm font-medium text-text-secondary">Base URL:</dt>
                <dd className="text-sm text-text-primary">{selectedConfig.baseUrl}</dd>
              </div>
            )}
            <div>
              <dt className="text-sm font-medium text-text-secondary">API Key:</dt>
              <dd className="text-sm text-text-primary">
                {selectedConfig.apiKey ? '••••••••' : 'Not provided'}
              </dd>
            </div>
          </dl>
          
          <div className="mt-4 p-3 bg-green-50 border border-google-green rounded-md">
            <p className="text-sm text-google-green">
              ✓ Configuration is ready to use for CV generation or chat refinement
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

/**
 * Usage in App.tsx:
 * 
 * import { ModelSelector, ModelConfig } from './components/ModelSelector';
 * 
 * function App() {
 *   const [modelConfig, setModelConfig] = useState<ModelConfig | null>(null);
 * 
 *   const handleModelSelect = (config: ModelConfig) => {
 *     setModelConfig(config);
 *     // Use config for CV generation or chat
 *   };
 * 
 *   return (
 *     <div>
 *       <ModelSelector onModelSelect={handleModelSelect} />
 *     </div>
 *   );
 * }
 */
