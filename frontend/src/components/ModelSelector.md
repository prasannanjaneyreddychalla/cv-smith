# ModelSelector Component

## Overview

The `ModelSelector` component provides a comprehensive UI for selecting and configuring AI providers and models. It supports multiple providers with auto-discovery capabilities and connection testing.

## Features

- **Multiple Provider Support**: OpenAI, Anthropic, Ollama, and custom OpenAI-compatible endpoints
- **Auto-Discovery**: Automatically detects available models for Ollama and custom endpoints
- **Manual Fallback**: Allows manual model name input when auto-discovery fails
- **Connection Testing**: Validates configuration before use
- **Session Storage**: API keys stored in session by default
- **Persistent Configuration**: Optional .env file storage for credentials
- **Error Handling**: Clear error messages for connection and configuration issues

## Requirements Satisfied

- **7.1**: Provider dropdown with OpenAI, Anthropic, Ollama, and Custom options
- **7.2**: API key input with session-only storage and .env save option
- **7.3**: Ollama auto-detection via local API at `http://localhost:11434`
- **7.4**: Custom endpoint configuration with base URL input and model discovery
- **7.5**: Connection test button to validate configuration
- **7.6**: Model selector persists configuration across sessions via local storage

## Props

### `ModelSelectorProps`

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `onModelSelect` | `(config: ModelConfig) => void` | Yes | - | Callback invoked when connection test succeeds |
| `disabled` | `boolean` | No | `false` | Disables all inputs and buttons |

### `ModelConfig`

The configuration object passed to `onModelSelect`:

```typescript
interface ModelConfig {
  provider: 'openai' | 'anthropic' | 'ollama' | 'custom';
  modelName: string;
  apiKey?: string;
  baseUrl?: string;
}
```

## Provider-Specific Behavior

### OpenAI

- **Models**: `gpt-4o`, `gpt-4o-mini` (predefined)
- **Requires**: API key
- **Auto-discovery**: No (uses predefined list)

### Anthropic

- **Models**: `claude-3-5-sonnet-20241022`, `claude-3-haiku-20240307` (predefined)
- **Requires**: API key
- **Auto-discovery**: No (uses predefined list)

### Ollama

- **Models**: Auto-detected from local Ollama instance
- **Requires**: Ollama running at `http://localhost:11434`
- **Auto-discovery**: Yes (queries `/api/tags` endpoint)
- **Fallback**: Shows error if Ollama is not running

### Custom OpenAI-Compatible

- **Models**: Auto-detected from custom endpoint
- **Requires**: Base URL
- **Optional**: API key (if endpoint requires authentication)
- **Auto-discovery**: Yes (queries `{baseUrl}/v1/models`)
- **Fallback**: Manual text input if discovery fails or returns empty list

## Usage Example

```typescript
import React, { useState } from 'react';
import { ModelSelector, ModelConfig } from './components/ModelSelector';

function MyApp() {
  const [modelConfig, setModelConfig] = useState<ModelConfig | null>(null);

  const handleModelSelect = (config: ModelConfig) => {
    console.log('Model configured:', config);
    setModelConfig(config);
    
    // Use config for API calls
    // e.g., apiClient.generateCV({ ...config, ... })
  };

  return (
    <div>
      <ModelSelector 
        onModelSelect={handleModelSelect}
        disabled={false}
      />
      
      {modelConfig && (
        <p>Using {modelConfig.provider} - {modelConfig.modelName}</p>
      )}
    </div>
  );
}
```

## State Management

The component manages the following internal state:

- `provider`: Currently selected provider
- `models`: List of available models (from auto-discovery or predefined)
- `selectedModel`: Currently selected model from dropdown
- `apiKey`: API key entered by user
- `baseUrl`: Custom endpoint base URL
- `customModelInput`: Manual model name input (fallback)
- `saveToEnv`: Whether to persist API key to .env file
- `connectionStatus`: Result of connection test ('idle' | 'success' | 'error')
- `errorMessage`: Error message to display
- `useManualInput`: Whether to show manual input instead of dropdown

## API Integration

The component uses the following API client methods:

### `apiClient.getConfig()`

Loads saved configuration from backend on mount. Pre-populates fields if values exist in .env file.

### `apiClient.getModels(provider, baseUrl?, apiKey?)`

Fetches available models for the selected provider:

- **Ollama**: Queries `http://localhost:11434/api/tags`
- **Custom**: Queries `{baseUrl}/v1/models`
- **OpenAI/Anthropic**: Returns predefined list

## Error Handling

The component handles the following error scenarios:

1. **Ollama Not Running**: Shows error message prompting user to start Ollama
2. **Custom Endpoint Unreachable**: Falls back to manual model input
3. **Empty Model List**: Falls back to manual model input with explanation
4. **Missing Required Fields**: Shows validation error on connection test
5. **Connection Test Failure**: Displays error message with details

## Styling

The component uses Tailwind CSS with the Google Slides-inspired color palette:

- **Primary Color**: `google-blue` (#1A73E8)
- **Hover Color**: `google-blue-hover` (#1765CC)
- **Success Color**: `google-green` (#1E8E3E)
- **Error Color**: `google-red` (#D93025)
- **Surface**: `surface` (#F8F9FA)
- **Border**: `border` (#DADCE0)
- **Text**: `text-primary` (#202124), `text-secondary` (#5F6368)

## Accessibility

- All inputs have associated labels
- Disabled states are clearly indicated
- Loading states show spinner with descriptive text
- Error messages are displayed inline near relevant fields
- Focus states use visible ring indicators

## Future Enhancements

Potential improvements for future iterations:

1. **Model Metadata**: Display model capabilities, context length, pricing
2. **Recent Models**: Show recently used models for quick selection
3. **Model Comparison**: Side-by-side comparison of model features
4. **Advanced Settings**: Temperature, max tokens, top-p configuration
5. **Batch Testing**: Test multiple configurations at once
6. **Usage Tracking**: Display API usage and costs

## Testing

To test the component:

1. **OpenAI**: Enter valid OpenAI API key, select model, test connection
2. **Anthropic**: Enter valid Anthropic API key, select model, test connection
3. **Ollama**: Start Ollama locally, verify auto-detection works
4. **Custom**: Enter custom endpoint URL, verify model discovery or manual input
5. **Error Cases**: Test with invalid credentials, unreachable endpoints
6. **Persistence**: Verify .env save option works correctly

## Troubleshooting

### Models not loading for Ollama

- Ensure Ollama is running: `ollama serve`
- Check Ollama is accessible at `http://localhost:11434`
- Verify at least one model is installed: `ollama list`

### Custom endpoint model discovery fails

- Verify endpoint is reachable
- Check endpoint implements `/v1/models` route
- Ensure API key is correct (if required)
- Use manual input as fallback

### Connection test fails

- Verify API key is correct
- Check network connectivity
- Ensure provider service is not experiencing outages
- Review error message for specific details
