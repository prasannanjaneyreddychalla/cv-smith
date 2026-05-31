/**
 * Model Selector Component
 * 
 * Allows users to select AI provider and model with auto-discovery support.
 * Supports OpenAI, Anthropic, Ollama, and custom OpenAI-compatible endpoints.
 * 
 * Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6
 */

import React, { useState, useEffect } from 'react';
import { apiClient } from '../api/client';

type Provider = 'openai' | 'anthropic' | 'ollama' | 'custom';

interface ModelSelectorProps {
  onModelSelect: (config: ModelConfig) => void;
  disabled?: boolean;
}

export interface ModelConfig {
  provider: Provider;
  modelName: string;
  apiKey?: string;
  baseUrl?: string;
}

const PREDEFINED_MODELS: Record<string, string[]> = {
  openai: ['gpt-4o', 'gpt-4o-mini'],
  anthropic: ['claude-3-5-sonnet-20241022', 'claude-3-haiku-20240307'],
};

export const ModelSelector: React.FC<ModelSelectorProps> = ({ onModelSelect, disabled = false }) => {
  const [provider, setProvider] = useState<Provider>('openai');
  const [models, setModels] = useState<string[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [apiKey, setApiKey] = useState<string>('');
  const [baseUrl, setBaseUrl] = useState<string>('');
  const [customModelInput, setCustomModelInput] = useState<string>('');
  const [saveToEnv, setSaveToEnv] = useState<boolean>(false);
  
  const [isLoadingModels, setIsLoadingModels] = useState<boolean>(false);
  const [isTesting, setIsTesting] = useState<boolean>(false);
  const [connectionStatus, setConnectionStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [errorMessage, setErrorMessage] = useState<string>('');
  const [useManualInput, setUseManualInput] = useState<boolean>(false);

  // Load models when provider changes
  useEffect(() => {
    loadModels();
  }, [provider, baseUrl, apiKey]);

  // Load configuration from backend on mount
  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      const config = await apiClient.getConfig();
      
      // Pre-populate fields from config if available
      if (config.openai_api_key) {
        setApiKey(config.openai_api_key);
      }
      if (config.custom_endpoint_url) {
        setBaseUrl(config.custom_endpoint_url);
      }
      if (config.custom_model_name) {
        setCustomModelInput(config.custom_model_name);
      }
    } catch (error) {
      console.error('Failed to load config:', error);
    }
  };

  const loadModels = async () => {
    setIsLoadingModels(true);
    setErrorMessage('');
    setUseManualInput(false);
    
    try {
      if (provider === 'openai' || provider === 'anthropic') {
        // Use predefined models
        const modelList = PREDEFINED_MODELS[provider];
        setModels(modelList);
        setSelectedModel(modelList[0]);
      } else if (provider === 'ollama') {
        // Auto-detect Ollama models
        try {
          const modelList = await apiClient.getModels('ollama');
          if (modelList.length > 0) {
            setModels(modelList);
            setSelectedModel(modelList[0]);
          } else {
            setErrorMessage('No Ollama models found. Is Ollama running?');
            setModels([]);
          }
        } catch (error) {
          setErrorMessage('Failed to connect to Ollama. Is it running at http://localhost:11434?');
          setModels([]);
        }
      } else if (provider === 'custom') {
        // Try to discover models from custom endpoint
        if (baseUrl) {
          try {
            const modelList = await apiClient.getModels('custom', baseUrl, apiKey || undefined);
            if (modelList.length > 0) {
              setModels(modelList);
              setSelectedModel(modelList[0]);
              setUseManualInput(false);
            } else {
              // Fallback to manual input
              setUseManualInput(true);
              setModels([]);
              setErrorMessage('Model discovery returned empty list. Please enter model name manually.');
            }
          } catch (error) {
            // Fallback to manual input
            setUseManualInput(true);
            setModels([]);
            setErrorMessage('Model discovery failed. Please enter model name manually.');
          }
        } else {
          setUseManualInput(true);
          setModels([]);
        }
      }
    } catch (error) {
      setErrorMessage(`Failed to load models: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setModels([]);
    } finally {
      setIsLoadingModels(false);
    }
  };

  const testConnection = async () => {
    setIsTesting(true);
    setConnectionStatus('idle');
    setErrorMessage('');

    try {
      const modelName = provider === 'custom' && useManualInput ? customModelInput : selectedModel;
      
      if (!modelName) {
        throw new Error('Please select or enter a model name');
      }

      if ((provider === 'openai' || provider === 'anthropic') && !apiKey) {
        throw new Error('API key is required');
      }

      if (provider === 'custom' && !baseUrl) {
        throw new Error('Base URL is required for custom endpoints');
      }

      // Test by attempting to get models (lightweight operation)
      await apiClient.getModels(
        provider,
        provider === 'custom' ? baseUrl : undefined,
        apiKey || undefined
      );

      setConnectionStatus('success');
      
      // Notify parent component
      onModelSelect({
        provider,
        modelName,
        apiKey: apiKey || undefined,
        baseUrl: provider === 'custom' ? baseUrl : undefined,
      });
    } catch (error) {
      setConnectionStatus('error');
      setErrorMessage(error instanceof Error ? error.message : 'Connection test failed');
    } finally {
      setIsTesting(false);
    }
  };

  const handleProviderChange = (newProvider: Provider) => {
    setProvider(newProvider);
    setSelectedModel('');
    setConnectionStatus('idle');
    setErrorMessage('');
    
    // Clear provider-specific fields
    if (newProvider !== 'custom') {
      setBaseUrl('');
      setCustomModelInput('');
    }
  };

  const requiresApiKey = provider === 'openai' || provider === 'anthropic';
  const showCustomEndpoint = provider === 'custom';

  return (
    <div className="bg-white border border-border rounded-lg p-6">
      <h2 className="text-xl font-semibold text-text-primary mb-4">
        Select AI Model
      </h2>

      {/* Provider Selection */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-text-primary mb-2">
          Provider
        </label>
        <select
          value={provider}
          onChange={(e) => handleProviderChange(e.target.value as Provider)}
          disabled={disabled}
          className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
        >
          <option value="openai">OpenAI</option>
          <option value="anthropic">Anthropic</option>
          <option value="ollama">Ollama (Local)</option>
          <option value="custom">Custom OpenAI-Compatible</option>
        </select>
      </div>

      {/* Custom Endpoint Configuration */}
      {showCustomEndpoint && (
        <div className="mb-4">
          <label className="block text-sm font-medium text-text-primary mb-2">
            Base URL
          </label>
          <input
            type="text"
            value={baseUrl}
            onChange={(e) => setBaseUrl(e.target.value)}
            onBlur={loadModels}
            placeholder="https://api.example.com"
            disabled={disabled}
            className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
          />
          <p className="text-xs text-text-secondary mt-1">
            The endpoint will be queried at /v1/models for auto-discovery
          </p>
        </div>
      )}

      {/* Model Selection */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-text-primary mb-2">
          Model
        </label>
        
        {isLoadingModels ? (
          <div className="flex items-center text-text-secondary">
            <svg className="animate-spin h-5 w-5 mr-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Loading models...
          </div>
        ) : useManualInput || (provider === 'custom' && models.length === 0) ? (
          <input
            type="text"
            value={customModelInput}
            onChange={(e) => setCustomModelInput(e.target.value)}
            placeholder="Enter model name (e.g., gpt-3.5-turbo)"
            disabled={disabled}
            className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
          />
        ) : (
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            disabled={disabled || models.length === 0}
            className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
          >
            {models.length === 0 ? (
              <option value="">No models available</option>
            ) : (
              models.map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))
            )}
          </select>
        )}
      </div>

      {/* API Key Input */}
      {requiresApiKey && (
        <div className="mb-4">
          <label className="block text-sm font-medium text-text-primary mb-2">
            API Key
          </label>
          <input
            type="password"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            placeholder="Enter your API key"
            disabled={disabled}
            className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
          />
          <div className="flex items-center mt-2">
            <input
              type="checkbox"
              id="saveToEnv"
              checked={saveToEnv}
              onChange={(e) => setSaveToEnv(e.target.checked)}
              disabled={disabled}
              className="h-4 w-4 text-google-blue focus:ring-google-blue border-border rounded"
            />
            <label htmlFor="saveToEnv" className="ml-2 text-sm text-text-secondary">
              Save to .env file
            </label>
          </div>
          <p className="text-xs text-text-secondary mt-1">
            Stored in session only unless saved to .env
          </p>
        </div>
      )}

      {/* Custom Endpoint API Key (Optional) */}
      {showCustomEndpoint && (
        <div className="mb-4">
          <label className="block text-sm font-medium text-text-primary mb-2">
            API Key (Optional)
          </label>
          <input
            type="password"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            placeholder="Enter API key if required"
            disabled={disabled}
            className="w-full px-3 py-2 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-google-blue focus:border-transparent disabled:bg-surface disabled:text-text-secondary"
          />
        </div>
      )}

      {/* Error Message */}
      {errorMessage && (
        <div className="mb-4 p-3 bg-red-50 border border-google-red rounded-md">
          <p className="text-sm text-google-red">{errorMessage}</p>
        </div>
      )}

      {/* Connection Test Button */}
      <button
        onClick={testConnection}
        disabled={disabled || isTesting || isLoadingModels}
        className="w-full px-4 py-2 bg-google-blue text-white rounded-md hover:bg-google-blue-hover focus:outline-none focus:ring-2 focus:ring-google-blue focus:ring-offset-2 disabled:bg-surface disabled:text-text-secondary disabled:cursor-not-allowed transition-colors"
      >
        {isTesting ? (
          <span className="flex items-center justify-center">
            <svg className="animate-spin h-5 w-5 mr-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Testing Connection...
          </span>
        ) : (
          'Test Connection'
        )}
      </button>

      {/* Connection Status */}
      {connectionStatus === 'success' && (
        <div className="mt-4 p-3 bg-green-50 border border-google-green rounded-md">
          <div className="flex items-center">
            <svg className="h-5 w-5 text-google-green mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
            </svg>
            <p className="text-sm text-google-green font-medium">Connected successfully</p>
          </div>
        </div>
      )}
    </div>
  );
};
